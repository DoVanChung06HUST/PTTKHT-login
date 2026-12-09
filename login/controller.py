"""Tầng nghiệp vụ - lớp điều khiển (Control) của use case Đăng nhập."""
import secrets
from datetime import datetime, timedelta
from typing import Callable, Optional

from .entities import (MESSAGES, Account, LoginResult, LoginStatus, Session)
from .repository import AccountRepository, LoginLogRepository, SessionRepository
from .security import PasswordHasher

MAX_FAILED_ATTEMPTS = 5                    # BR3
LOCK_DURATION = timedelta(minutes=15)      # BR3
SESSION_TIMEOUT = timedelta(minutes=30)    # BR5


class LoginController:
    def __init__(self, accounts: AccountRepository, sessions: SessionRepository,
                 logs: LoginLogRepository, hasher: PasswordHasher,
                 clock: Callable[[], datetime] = datetime.now):
        self.accounts = accounts
        self.sessions = sessions
        self.logs = logs
        self.hasher = hasher
        self.clock = clock

    # ---- Luồng chính của use case ----
    def login(self, username: str, password: str) -> LoginResult:
        username = (username or "").strip()
        now = self.clock()

        # Bước 4: kiểm tra dữ liệu nhập (luồng 4a)
        if not username or not password:
            return self._result(LoginStatus.EMPTY_INPUT)

        # Bước 5: tìm tài khoản theo tên đăng nhập
        acc = self.accounts.find_by_username(username)
        if acc is None:                                   # luồng 5a
            self.logs.add(None, username, now, False, "USER_NOT_FOUND")
            return self._result(LoginStatus.INVALID_CREDENTIALS)

        if acc.is_disabled():                             # luồng 5b
            self.logs.add(acc.id, username, now, False, "DISABLED")
            return self._result(LoginStatus.DISABLED)

        if acc.is_temporarily_locked(now):                # luồng 5c
            self.logs.add(acc.id, username, now, False, "LOCKED")
            return self._locked_result(acc, now)

        # Bước 6: xác thực mật khẩu
        if not self.hasher.verify(password, acc.salt, acc.password_hash):
            return self._handle_wrong_password(acc, now)  # luồng 6a, 6b

        # Bước 7: thành công - đặt lại bộ đếm, tạo phiên, ghi nhật ký
        acc.failed_attempts = 0
        acc.locked_until = None
        self.accounts.update_login_state(acc)
        session = Session(secrets.token_urlsafe(32), acc.id, now, now + SESSION_TIMEOUT)
        self.sessions.save(session)
        self.logs.add(acc.id, username, now, True, "OK")
        return LoginResult(LoginStatus.SUCCESS, MESSAGES[LoginStatus.SUCCESS],
                           session, acc)

    def logout(self, token: str) -> None:
        self.sessions.delete(token)

    def validate_session(self, token: str) -> Optional[Session]:
        """Trả về phiên nếu còn hiệu lực, ngược lại hủy phiên và trả None."""
        s = self.sessions.find(token)
        if s is None:
            return None
        if s.is_expired(self.clock()):
            self.sessions.delete(token)
            return None
        return s

    # ---- Hàm hỗ trợ ----
    def _handle_wrong_password(self, acc: Account, now: datetime) -> LoginResult:
        acc.failed_attempts += 1
        if acc.failed_attempts >= MAX_FAILED_ATTEMPTS:    # luồng 6b
            acc.failed_attempts = 0
            acc.locked_until = now + LOCK_DURATION
            self.accounts.update_login_state(acc)
            self.logs.add(acc.id, acc.username, now, False, "WRONG_PASSWORD_LOCKED")
            return self._locked_result(acc, now)
        self.accounts.update_login_state(acc)
        self.logs.add(acc.id, acc.username, now, False, "WRONG_PASSWORD")
        return self._result(LoginStatus.INVALID_CREDENTIALS)

    def _locked_result(self, acc: Account, now: datetime) -> LoginResult:
        minutes = max(1, -(-int((acc.locked_until - now).total_seconds()) // 60))
        return LoginResult(LoginStatus.LOCKED,
                           MESSAGES[LoginStatus.LOCKED].format(minutes=minutes))

    @staticmethod
    def _result(status: LoginStatus) -> LoginResult:
        return LoginResult(status, MESSAGES[status])

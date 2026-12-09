"""Tầng nghiệp vụ - các lớp thực thể (Entity)."""
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Optional


class AccountStatus(str, Enum):
    ACTIVE = "ACTIVE"        # đang hoạt động
    DISABLED = "DISABLED"    # bị quản trị viên vô hiệu hóa


@dataclass
class Account:
    id: int
    username: str
    password_hash: str
    salt: str
    full_name: str
    status: AccountStatus
    failed_attempts: int = 0
    locked_until: Optional[datetime] = None

    def is_disabled(self) -> bool:
        return self.status == AccountStatus.DISABLED

    def is_temporarily_locked(self, now: datetime) -> bool:
        return self.locked_until is not None and now < self.locked_until


@dataclass
class Session:
    token: str
    account_id: int
    created_at: datetime
    expires_at: datetime

    def is_expired(self, now: datetime) -> bool:
        return now >= self.expires_at


class LoginStatus(str, Enum):
    SUCCESS = "SUCCESS"
    EMPTY_INPUT = "EMPTY_INPUT"
    INVALID_CREDENTIALS = "INVALID_CREDENTIALS"
    LOCKED = "LOCKED"
    DISABLED = "DISABLED"


MESSAGES = {
    LoginStatus.SUCCESS: "Đăng nhập thành công.",
    LoginStatus.EMPTY_INPUT: "Vui lòng nhập đầy đủ tên đăng nhập và mật khẩu.",
    LoginStatus.INVALID_CREDENTIALS: "Tên đăng nhập hoặc mật khẩu không đúng.",
    LoginStatus.LOCKED: "Tài khoản tạm khóa do nhập sai nhiều lần. Thử lại sau {minutes} phút.",
    LoginStatus.DISABLED: "Tài khoản đã bị vô hiệu hóa. Liên hệ quản trị viên.",
}


@dataclass
class LoginResult:
    status: LoginStatus
    message: str
    session: Optional[Session] = None
    account: Optional[Account] = None

    @property
    def ok(self) -> bool:
        return self.status == LoginStatus.SUCCESS

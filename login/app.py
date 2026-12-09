"""Khởi tạo các thành phần và dữ liệu mẫu."""
from .controller import LoginController
from .entities import AccountStatus
from .repository import (AccountRepository, Database, LoginLogRepository,
                         SessionRepository)
from .security import PasswordHasher

SAMPLE_ACCOUNTS = [
    # username, password, full name, status
    ("admin", "Admin@123", "Quản trị viên", AccountStatus.ACTIVE),
    ("chung", "Chung@2026", "Đỗ Văn Chung", AccountStatus.ACTIVE),
    ("khoa", "Khoa@123", "Tài khoản bị vô hiệu hóa", AccountStatus.DISABLED),
]


def build(db_path: str = "login.db", clock=None):
    db = Database(db_path)
    hasher = PasswordHasher()
    accounts = AccountRepository(db)
    for username, pwd, name, status in SAMPLE_ACCOUNTS:
        if accounts.find_by_username(username) is None:
            salt = hasher.new_salt()
            accounts.add(username, hasher.hash(pwd, salt), salt, name, status)
    kwargs = {"clock": clock} if clock else {}
    controller = LoginController(accounts, SessionRepository(db),
                                 LoginLogRepository(db), hasher, **kwargs)
    return controller, db

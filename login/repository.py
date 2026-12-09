"""Tầng truy cập dữ liệu (SQLite). Mọi truy vấn đều tham số hóa (chống SQL Injection)."""
import sqlite3
from datetime import datetime
from typing import Optional

from .entities import Account, AccountStatus, Session

SCHEMA = """
CREATE TABLE IF NOT EXISTS accounts (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    username        TEXT    NOT NULL UNIQUE,
    password_hash   TEXT    NOT NULL,
    salt            TEXT    NOT NULL,
    full_name       TEXT    NOT NULL,
    status          TEXT    NOT NULL DEFAULT 'ACTIVE'
                    CHECK (status IN ('ACTIVE','DISABLED')),
    failed_attempts INTEGER NOT NULL DEFAULT 0 CHECK (failed_attempts >= 0),
    locked_until    TEXT
);
CREATE TABLE IF NOT EXISTS sessions (
    token      TEXT PRIMARY KEY,
    account_id INTEGER NOT NULL REFERENCES accounts(id),
    created_at TEXT NOT NULL,
    expires_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS login_logs (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    account_id INTEGER REFERENCES accounts(id),
    username   TEXT NOT NULL,
    login_time TEXT NOT NULL,
    success    INTEGER NOT NULL CHECK (success IN (0,1)),
    reason     TEXT NOT NULL
);
"""


def _dt(s: Optional[str]) -> Optional[datetime]:
    return datetime.fromisoformat(s) if s else None


class Database:
    def __init__(self, path: str = "login.db"):
        self.conn = sqlite3.connect(path)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys = ON")
        self.conn.executescript(SCHEMA)


class AccountRepository:
    def __init__(self, db: Database):
        self.conn = db.conn

    def find_by_username(self, username: str) -> Optional[Account]:
        row = self.conn.execute(
            "SELECT * FROM accounts WHERE username = ?", (username,)).fetchone()
        if row is None:
            return None
        return Account(row["id"], row["username"], row["password_hash"], row["salt"],
                       row["full_name"], AccountStatus(row["status"]),
                       row["failed_attempts"], _dt(row["locked_until"]))

    def add(self, username, password_hash, salt, full_name,
            status=AccountStatus.ACTIVE) -> int:
        cur = self.conn.execute(
            "INSERT INTO accounts(username, password_hash, salt, full_name, status) "
            "VALUES (?,?,?,?,?)",
            (username, password_hash, salt, full_name, status.value))
        self.conn.commit()
        return cur.lastrowid

    def update_login_state(self, acc: Account) -> None:
        self.conn.execute(
            "UPDATE accounts SET failed_attempts = ?, locked_until = ? WHERE id = ?",
            (acc.failed_attempts,
             acc.locked_until.isoformat() if acc.locked_until else None, acc.id))
        self.conn.commit()


class SessionRepository:
    def __init__(self, db: Database):
        self.conn = db.conn

    def save(self, s: Session) -> None:
        self.conn.execute("INSERT INTO sessions VALUES (?,?,?,?)",
                          (s.token, s.account_id, s.created_at.isoformat(),
                           s.expires_at.isoformat()))
        self.conn.commit()

    def find(self, token: str) -> Optional[Session]:
        row = self.conn.execute("SELECT * FROM sessions WHERE token = ?",
                                (token,)).fetchone()
        if row is None:
            return None
        return Session(row["token"], row["account_id"],
                       _dt(row["created_at"]), _dt(row["expires_at"]))

    def delete(self, token: str) -> None:
        self.conn.execute("DELETE FROM sessions WHERE token = ?", (token,))
        self.conn.commit()


class LoginLogRepository:
    def __init__(self, db: Database):
        self.conn = db.conn

    def add(self, account_id, username, time: datetime, success: bool, reason: str):
        self.conn.execute(
            "INSERT INTO login_logs(account_id, username, login_time, success, reason) "
            "VALUES (?,?,?,?,?)",
            (account_id, username, time.isoformat(sep=" ", timespec="seconds"),
             int(success), reason))
        self.conn.commit()

    def recent(self, limit: int = 10):
        return self.conn.execute(
            "SELECT username, login_time, success, reason FROM login_logs "
            "ORDER BY id DESC LIMIT ?", (limit,)).fetchall()

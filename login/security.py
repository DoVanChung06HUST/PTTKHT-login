"""Băm mật khẩu: PBKDF2-HMAC-SHA256 + salt ngẫu nhiên (không lưu mật khẩu rõ)."""
import hashlib
import hmac
import secrets

ITERATIONS = 120_000


class PasswordHasher:
    def new_salt(self) -> str:
        return secrets.token_hex(16)

    def hash(self, password: str, salt: str) -> str:
        dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"),
                                 bytes.fromhex(salt), ITERATIONS)
        return dk.hex()

    def verify(self, password: str, salt: str, expected_hash: str) -> bool:
        # so sánh thời gian hằng, tránh tấn công timing
        return hmac.compare_digest(self.hash(password, salt), expected_hash)

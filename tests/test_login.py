"""Kiểm thử use case Đăng nhập: python -m unittest -v"""
import unittest
from datetime import datetime, timedelta

from login.app import build
from login.entities import LoginStatus


class FakeClock:
    def __init__(self):
        self.now = datetime(2026, 12, 10, 8, 0, 0)

    def __call__(self):
        return self.now

    def advance(self, **kw):
        self.now += timedelta(**kw)


class LoginTest(unittest.TestCase):
    def setUp(self):
        self.clock = FakeClock()
        self.ctl, self.db = build(":memory:", clock=self.clock)

    def test_01_dang_nhap_dung(self):
        r = self.ctl.login("chung", "Chung@2026")
        self.assertEqual(r.status, LoginStatus.SUCCESS)
        self.assertIsNotNone(self.ctl.validate_session(r.session.token))

    def test_02_sai_mat_khau(self):
        r = self.ctl.login("chung", "sai")
        self.assertEqual(r.status, LoginStatus.INVALID_CREDENTIALS)

    def test_03_tai_khoan_khong_ton_tai_cung_thong_bao(self):
        r1 = self.ctl.login("khongco", "abc")
        r2 = self.ctl.login("chung", "abc")
        self.assertEqual(r1.status, LoginStatus.INVALID_CREDENTIALS)
        self.assertEqual(r1.message, r2.message)  # BR2: không lộ tài khoản tồn tại

    def test_04_bo_trong(self):
        for u, p in (("", "x"), ("chung", ""), ("   ", "   ")):
            self.assertEqual(self.ctl.login(u, p).status, LoginStatus.EMPTY_INPUT)

    def test_05_tai_khoan_bi_vo_hieu_hoa(self):
        self.assertEqual(self.ctl.login("khoa", "Khoa@123").status, LoginStatus.DISABLED)

    def test_06_sai_5_lan_bi_khoa(self):
        for _ in range(4):
            self.assertEqual(self.ctl.login("chung", "sai").status,
                             LoginStatus.INVALID_CREDENTIALS)
        self.assertEqual(self.ctl.login("chung", "sai").status, LoginStatus.LOCKED)
        # đang khóa thì mật khẩu đúng cũng bị từ chối
        self.assertEqual(self.ctl.login("chung", "Chung@2026").status, LoginStatus.LOCKED)

    def test_07_het_thoi_gian_khoa(self):
        for _ in range(5):
            self.ctl.login("chung", "sai")
        self.clock.advance(minutes=15)
        self.assertTrue(self.ctl.login("chung", "Chung@2026").ok)

    def test_08_dang_nhap_dung_dat_lai_bo_dem(self):
        for _ in range(4):
            self.ctl.login("chung", "sai")
        self.assertTrue(self.ctl.login("chung", "Chung@2026").ok)
        for _ in range(4):  # bộ đếm đã về 0 nên 4 lần sai tiếp theo chưa bị khóa
            self.assertEqual(self.ctl.login("chung", "sai").status,
                             LoginStatus.INVALID_CREDENTIALS)

    def test_09_sql_injection(self):
        r = self.ctl.login("' OR '1'='1' --", "' OR '1'='1")
        self.assertEqual(r.status, LoginStatus.INVALID_CREDENTIALS)

    def test_10_dang_xuat_va_het_phien(self):
        r = self.ctl.login("admin", "Admin@123")
        self.ctl.logout(r.session.token)
        self.assertIsNone(self.ctl.validate_session(r.session.token))
        r = self.ctl.login("admin", "Admin@123")
        self.clock.advance(minutes=31)
        self.assertIsNone(self.ctl.validate_session(r.session.token))

    def test_11_mat_khau_khong_luu_dang_ro(self):
        row = self.db.conn.execute(
            "SELECT password_hash FROM accounts WHERE username='chung'").fetchone()
        self.assertNotIn("Chung@2026", row["password_hash"])

    def test_12_ghi_nhat_ky(self):
        self.ctl.login("chung", "sai")
        self.ctl.login("chung", "Chung@2026")
        rows = self.db.conn.execute(
            "SELECT success, reason FROM login_logs ORDER BY id").fetchall()
        self.assertEqual([(r["success"], r["reason"]) for r in rows],
                         [(0, "WRONG_PASSWORD"), (1, "OK")])


if __name__ == "__main__":
    unittest.main()

"""Giao diện dòng lệnh (dùng khi máy không có Tkinter)."""
from getpass import getpass

from .controller import LoginController


def run_cli(controller: LoginController):
    print("=== ĐĂNG NHẬP HỆ THỐNG (gõ Ctrl+C để thoát) ===")
    while True:
        try:
            username = input("Tên đăng nhập: ")
            password = getpass("Mật khẩu: ")
        except (KeyboardInterrupt, EOFError):
            print("\nĐã hủy.")
            return
        result = controller.login(username, password)
        print(">>", result.message)
        if result.ok:
            print(f"Xin chào, {result.account.full_name}. "
                  f"Phiên hết hạn lúc {result.session.expires_at:%H:%M:%S}.")
            input("Nhấn Enter để đăng xuất...")
            controller.logout(result.session.token)
            print("Đã đăng xuất.\n")

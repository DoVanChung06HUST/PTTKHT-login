"""Chạy demo: python main.py  (giao diện Tkinter)  |  python main.py --cli"""
import sys

from login.app import build


def main():
    controller, db = build("login.db")
    if "--cli" not in sys.argv:
        try:
            from login.ui_gui import run_gui
            run_gui(controller, db)
            return
        except Exception as exc:  # không có Tkinter / không có màn hình
            print(f"Không mở được giao diện đồ họa ({exc}). Chuyển sang dòng lệnh.")
    from login.ui_cli import run_cli
    run_cli(controller)


if __name__ == "__main__":
    main()

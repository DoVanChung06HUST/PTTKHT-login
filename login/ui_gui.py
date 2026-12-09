"""Tầng giao diện (Boundary) - Tkinter: LoginForm và MainScreen."""
import tkinter as tk
from tkinter import ttk

from .controller import LoginController
from .repository import LoginLogRepository


class LoginForm(ttk.Frame):
    def __init__(self, master, controller: LoginController, on_success):
        super().__init__(master, padding=24)
        self.controller = controller
        self.on_success = on_success
        self.username = tk.StringVar()
        self.password = tk.StringVar()
        self.message = tk.StringVar()

        ttk.Label(self, text="ĐĂNG NHẬP HỆ THỐNG",
                  font=("Segoe UI", 14, "bold")).grid(row=0, column=0, columnspan=2, pady=(0, 16))
        ttk.Label(self, text="Tên đăng nhập").grid(row=1, column=0, sticky="w", pady=4, padx=(0, 10))
        self.e_user = ttk.Entry(self, textvariable=self.username, width=28)
        self.e_user.grid(row=1, column=1, pady=4)
        ttk.Label(self, text="Mật khẩu").grid(row=2, column=0, sticky="w", pady=4, padx=(0, 10))
        ttk.Entry(self, textvariable=self.password, show="•", width=28).grid(row=2, column=1, pady=4)
        ttk.Label(self, textvariable=self.message, foreground="#b00020",
                  wraplength=300).grid(row=3, column=0, columnspan=2, pady=8)
        btns = ttk.Frame(self)
        btns.grid(row=4, column=0, columnspan=2)
        ttk.Button(btns, text="Đăng nhập", command=self.submit).pack(side="left", padx=4)
        ttk.Button(btns, text="Hủy", command=master.destroy).pack(side="left", padx=4)
        master.bind("<Return>", lambda _e: self.submit())
        self.e_user.focus()

    def submit(self):
        result = self.controller.login(self.username.get(), self.password.get())
        if result.ok:
            self.on_success(result)
        else:
            self.message.set(result.message)
            self.password.set("")


class MainScreen(ttk.Frame):
    def __init__(self, master, controller: LoginController, result, logs, on_logout):
        super().__init__(master, padding=24)
        self.controller = controller
        self.token = result.session.token
        ttk.Label(self, text=f"Xin chào, {result.account.full_name}",
                  font=("Segoe UI", 14, "bold")).pack(anchor="w")
        ttk.Label(self, text=f"Phiên hết hạn lúc {result.session.expires_at:%H:%M:%S}").pack(anchor="w", pady=(4, 12))
        ttk.Label(self, text="Nhật ký đăng nhập gần đây:").pack(anchor="w")
        tree = ttk.Treeview(self, columns=("u", "t", "s", "r"), show="headings", height=6)
        for col, text, w in (("u", "Tài khoản", 80), ("t", "Thời điểm", 150),
                             ("s", "Kết quả", 90), ("r", "Lý do", 190)):
            tree.heading(col, text=text)
            tree.column(col, width=w)
        for row in logs.recent(6):
            tree.insert("", "end", values=(row["username"], row["login_time"],
                                           "Thành công" if row["success"] else "Thất bại",
                                           row["reason"]))
        tree.pack(fill="x", pady=4)
        ttk.Button(self, text="Đăng xuất", command=lambda: on_logout(self.token)).pack(anchor="e", pady=8)


def run_gui(controller: LoginController, db):
    root = tk.Tk()
    root.title("Demo Đăng nhập")
    root.resizable(False, False)
    logs = LoginLogRepository(db)
    current = {"frame": None}

    def show(frame):
        if current["frame"] is not None:
            current["frame"].destroy()
        current["frame"] = frame
        frame.pack()

    def to_login():
        show(LoginForm(root, controller, to_main))

    def to_main(result):
        show(MainScreen(root, controller, result, logs, logout))

    def logout(token):
        controller.logout(token)
        to_login()

    to_login()
    root.mainloop()

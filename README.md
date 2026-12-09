# PTTKHT – Phân tích và thiết kế use case Đăng nhập

Chương trình minh họa cho bài tập học phần **Phân tích và thiết kế hệ thống (MI3120)**, Đại học Bách khoa Hà Nội.
Người dùng đăng nhập bằng tên đăng nhập và mật khẩu.

## Thiết kế

- Phân tích theo mô hình **Boundary – Control – Entity**; cài đặt theo kiến trúc 3 tầng.
- Mật khẩu lưu dạng băm PBKDF2-HMAC-SHA256 kèm salt riêng.
- Nhập sai 5 lần liên tiếp thì tài khoản bị khóa 15 phút; phiên làm việc hết hạn sau 30 phút.
- Mọi truy vấn SQL đều tham số hóa; nhật ký ghi lại mọi lần đăng nhập.

| Tầng | Tệp | Lớp |
|---|---|---|
| Giao diện (Boundary) | `login/ui_gui.py`, `login/ui_cli.py` | `LoginForm`, `MainScreen` |
| Nghiệp vụ (Control, Entity) | `login/controller.py`, `login/entities.py`, `login/security.py` | `LoginController`, `Account`, `Session`, `LoginResult`, `PasswordHasher` |
| Dữ liệu | `login/repository.py` | `AccountRepository`, `SessionRepository`, `LoginLogRepository` |

Mã PlantUML của các biểu đồ nằm trong `diagrams/`, ảnh trong `docs/images/`.

![Biểu đồ trình tự thiết kế](docs/images/07_seq_design.png)

## Chạy chương trình

Cần Python 3.9 trở lên (bản cài cho Windows đã có Tkinter), không phải cài thêm thư viện.

```bash
python main.py          # giao diện đồ họa
python main.py --cli    # giao diện dòng lệnh
python -m unittest -v   # chạy 12 ca kiểm thử
```

Lần chạy đầu tiên, chương trình tự tạo `login.db` với các tài khoản mẫu:

| Tên đăng nhập | Mật khẩu | Ghi chú |
|---|---|---|
| admin | Admin@123 | |
| chung | Chung@2026 | |
| khoa | Khoa@123 | bị vô hiệu hóa |

Muốn đặt lại dữ liệu thì xóa file `login.db`.

## Kiểm thử

![Kết quả unittest](docs/images/t00_unittest.png)

| Form đăng nhập | Đăng nhập thành công |
|---|---|
| ![](docs/images/1_form.png) | ![](docs/images/3_main.png) |
| **Sai mật khẩu** | **Để trống** |
| ![](docs/images/t02_sai_mk.png) | ![](docs/images/t04_bo_trong.png) |
| **Tài khoản bị vô hiệu hóa** | **Sai 5 lần, tài khoản bị khóa** |
| ![](docs/images/t05_vo_hieu_hoa.png) | ![](docs/images/t06_khoa.png) |
| **Tài khoản không tồn tại** | **Thử SQL Injection** |
| ![](docs/images/t03_khong_ton_tai.png) | ![](docs/images/t09_sql_injection.png) |

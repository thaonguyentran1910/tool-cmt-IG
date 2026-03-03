# Tool automation comment Instagram

Tool dùng để tự động comment vào bài viết của profile nghệ sĩ (**[@srchafreen](https://www.instagram.com/srchafreen/)**) bằng nhiều tài khoản Instagram có sẵn.

## Cài đặt

1. Cài Python 3.9 trở lên.
2. Tạo môi trường ảo (khuyến nghị):

   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```

3. Cài dependency:

   ```bash
   pip install -r requirements.txt
   ```

## Cấu hình

1. Copy file mẫu cấu hình:

   ```bash
   copy config.example.yaml config.yaml
   ```

2. Mở `config.yaml` và chỉnh:
   - **artist.profile_url**: giữ hoặc đổi sang profile Instagram cần comment.
   - **artist.posts_to_comment**: số bài gần nhất sẽ comment (1 = chỉ bài mới nhất).
   - **accounts**: thêm từng tài khoản comment (username + password).
   - **comments**: danh sách nội dung comment (mỗi tài khoản chọn ngẫu nhiên 1 câu).
   - **settings**: delay giữa các tài khoản, thư mục session (có thể giữ mặc định).

**Lưu ý:** Không commit `config.yaml` (đã có trong `.gitignore`) để tránh lộ mật khẩu.

## Chạy tool

```bash
python ig_comment_tool.py
```

- Lần đầu mỗi tài khoản: script sẽ đăng nhập và lưu session vào thư mục `sessions/`.
- Lần sau: dùng lại session, giảm nguy cơ bị challenge/2FA.
- Nếu bật 2FA: khi chạy sẽ nhắc nhập mã xác minh.

## Lưu ý bảo mật & ToS

- **Bảo mật:** Không đưa `config.yaml` hoặc file chứa mật khẩu lên Git / nơi công khai.
- **Instagram:** Tự động hóa có thể vi phạm [Điều khoản dịch vụ](https://help.instagram.com/581066165581870) của Instagram. Dùng với rủi ro của bạn; nên đặt `delay_between_accounts` ≥ 30–60 giây để giảm nguy cơ bị giới hạn hoặc khóa tài khoản.

## Cấu trúc thư mục

```
Tool cmt/
├── config.example.yaml   # Mẫu cấu hình
├── config.yaml           # Cấu hình thật (tự tạo, không commit)
├── ig_comment_tool.py    # Script chính
├── requirements.txt
├── sessions/             # Session đăng nhập (tự tạo, không commit)
└── README.md
```

# Security Checklist (Code Review)

Chỉ mở file này khi code đang review có xử lý input người dùng, truy vấn DB, xác thực/phân quyền, file/URL hoặc secret.

## 1. Secret & Credential
- [ ] Không hardcode API key, password, JWT secret, private key trong mã nguồn.
- [ ] Không in token/mật khẩu/PII ra log hoặc thông báo lỗi trả về client.

## 2. Injection & Input Validation
- [ ] Truy vấn SQL dùng parameterized query / ORM binding (không nối chuỗi `f"SELECT ... {user_input}"`).
- [ ] Không truyền trực tiếp input người dùng vào `eval()`, `exec()`, `subprocess(..., shell=True)`.
- [ ] Kiểm tra kiểu dữ liệu, độ dài và allow-list cho tham số đầu vào.

## 3. Auth, Access Control & File/Network Safety
- [ ] Kiểm tra quyền sở hữu tài nguyên (chống IDOR) ở phía server trước khi đọc/sửa/xóa.
- [ ] Validate đường dẫn file (chống path traversal `../`) và URL đầu ra (chống SSRF).

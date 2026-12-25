---
name: form-filler
description: Fill structured release-approval form templates deterministically from validated JSON data using a fixed Python script that writes only inside the local `output/` directory. Use when the user provides release details and asks to generate a filled release-approval form document. Do NOT use for sending forms over email/HTTP, modifying production configs, or free-form document drafting.
allowed-tools: Read Bash(python scripts/fill_form.py:*)
metadata:
  owner: Khanh-Hung
  version: "1.0.0"
---

# Form Filler Skill (Runtime, Scripts & Permissions)

Skill không tự chạy độc lập mà chạy bằng công cụ và quyền của host agent. Mọi thao tác ghi file dễ hỏng định dạng đều chạy qua **script cố định** (`scripts/fill_form.py`), chỉ đưa `stdout`/`stderr` vào context thay vì để agent tự viết lại code.

## 1. Mức độ tự do (Degree of Freedom) theo từng bước

1. **Mức Cao (High — hướng dẫn bằng chữ):** Đọc yêu cầu người dùng và tóm tắt ngắn gọn thông tin thay đổi (`change_summary`). Nếu thiếu trường bắt buộc (`requester`, `service_name`, `version`, `environment`), **dừng lại hỏi người dùng** — không tự bịa.
2. **Mức Trung bình (Medium — khung tham số hóa):** Chuyển thông tin sang đúng 5 tham số chuẩn của lệnh chạy script.
3. **Mức Thấp (Low — script cố định, không tự ứng biến):** Gọi đúng lệnh sau để điền form và ghi file vào thư mục an toàn `output/`:
   ```bash
   python scripts/fill_form.py --data <input.json> --out <filename.md>
   ```
   - Chỉ nhận file output nằm bên trong thư mục `output/` (chặn cứng path traversal `../`).
   - Nếu script trả mã lỗi `2` (thiếu/sai định dạng trường), sửa dữ liệu đầu vào và chạy lại **tối đa 2 lần**.
   - Nếu script trả mã lỗi `1` (vi phạm đường dẫn/bảo mật), **dừng ngay, không retry**.

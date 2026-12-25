---
name: code-review
description: Review source code files, pull requests, and git diffs for bugs, security risks, and maintainability issues, producing a structured severity-ranked report. Use when the user asks to review code, inspect a PR/diff, audit `.py`/`.ts`/`.js`/`.go` files, or check code quality before merging. Do NOT use for writing new features from scratch, running unit tests only, or reviewing non-code documents like markdown notes or slides.
---

# Code Review Skill

Quy trình review code có cấu trúc, ưu tiên lỗi ảnh hưởng lớn (bảo mật & correctness) trước khi góp ý phong cách code.

## 1. Quy trình thực hiện (4 bước)

1. **Chạy quét tự động trước (deterministic check):**
   Chạy script có sẵn để bắt nhanh các lỗi cơ bản (secret hardcode, lệnh debug thừa, hàm quá dài):
   ```bash
   python scripts/quick_scan.py <path_to_file_or_dir>
   ```
   - Nếu script lỗi do sai đường dẫn hoặc tham số, sửa input và chạy lại **tối đa 2 lần**.
2. **Đọc đúng tài liệu tham chiếu cần thiết (progressive disclosure):**
   - Nếu code liên quan đến auth, SQL, API input, file upload hoặc secret → đọc `references/security-checklist.md`.
   - Nếu code có logic phức tạp, hàm dài, lặp code hoặc thiếu xử lý lỗi → đọc `references/maintainability-checklist.md`.
   - Không đọc toàn bộ thư mục `references/` nếu nhánh đó không liên quan tới file đang review.
3. **Phân tích theo mức độ nghiêm trọng:**
   - **Critical (Blocker):** Lỗi bảo mật (SQLi, lộ secret, thiếu kiểm tra quyền), mất dữ liệu, crash chắc chắn xảy ra.
   - **Major:** Sai logic nghiệp vụ, race condition, thiếu xử lý lỗi, hiệu năng kém rõ rệt.
   - **Minor:** Đặt tên khó hiểu, code lặp, thiếu type hint, log debug thừa.
4. **Xuất báo cáo theo mẫu:**
   Dùng đúng cấu trúc trong `assets/review-report-template.md`. Mỗi nhận xét phải kèm **đường dẫn file + số dòng cụ thể + đề xuất cách sửa**.

## 2. Giới hạn & An toàn
- **Chỉ đọc và đề xuất sửa**, không tự ý ghi đè code hoặc tạo commit trừ khi người dùng yêu cầu rõ.
- Nếu cần vòng lặp *review → sửa → review lại*, dừng sau **tối đa 3 vòng**.
- Khi không đủ ngữ cảnh (ví dụ thiếu định nghĩa hàm/model ở file khác), ghi rõ vào mục *Open Questions* thay vì đoán.

---
name: test-case-generator
description: Generate structured, schema-validated QA test cases (positive, negative, boundary, and security) from a feature requirement specification using an ordered workflow and bounded validate-fix loop. Use when the user provides a requirement, user story, or API spec and asks to draft test cases or a test plan. Do NOT use for running automated test suites, fixing application source code, or answering general QA theory questions.
metadata:
  owner: Khanh-Hung
  version: "1.0.0"
---

# Test Case Generator Skill

Quy trình chuẩn gồm 5 bước theo thứ tự, có điểm ra quyết định rõ ràng và vòng lặp tự kiểm tra – sửa lỗi bị chặn cứng tối đa **3 vòng**.

## 1. Checklist thực hiện (copy và tick từng bước)

```text
- [ ] Bước 1: Kiểm tra đầu vào (Decision Point 1)
- [ ] Bước 2: Phác thảo danh sách test case ra JSON (draft.json)
- [ ] Bước 3: Chạy validator kiểm tra schema & độ phủ (vòng lặp tối đa 3 lần)
- [ ] Bước 4: Đánh giá điều kiện dừng (Decision Point 2)
- [ ] Bước 5: Xuất báo cáo cuối theo mẫu assets/test-case-report-template.md
```

## 2. Chi tiết từng bước & Điểm ra quyết định

### Bước 1 — Kiểm tra đầu vào *(Decision Point 1)*
- Xác nhận tài liệu yêu cầu có đủ: hành vi mong đợi, đầu vào hợp lệ và ràng buộc chính.
- **Nếu thiếu thông tin cốt lõi** (ví dụ: không có endpoint, không có quy tắc validate): **DỪNG NGAY** và liệt kê câu hỏi làm rõ — không tự bịa endpoint hay quy tắc nghiệp vụ.
- Nếu cần gợi ý các ca biên/bảo mật phổ biến, chỉ mở `references/edge-case-patterns.md` khi cần thiết.

### Bước 2 — Phác thảo test case ra JSON
Tạo file JSON mảng các object gồm đủ 6 trường: `id` (`TC-01`, `TC-02`...), `title`, `category` (`positive` | `negative` | `boundary` | `security`), `preconditions`, `steps` (mảng không rỗng), `expected_result`.

### Bước 3 — Vòng lặp kiểm tra → sửa lỗi *(Hard Cap: tối đa 3 vòng)*
Chạy script kiểm tra cố định:
```bash
python scripts/validate_test_cases.py <path_to_draft.json>
```
- **Nếu exit code = `0` (PASS):** Thoát vòng lặp và chuyển sang Bước 5.
- **Nếu exit code != `0` (FAIL) và số vòng < 3:** Đọc đúng danh sách lỗi từ `stdout`/`stderr`, sửa trực tiếp các lỗi đó trên file JSON, rồi chạy lại `validate_test_cases.py`.
- **Không được gửi lại y hệt file cũ** mà chưa sửa theo thông báo lỗi.

### Bước 4 — Xử lý khi chạm trần 3 vòng *(Decision Point 2)*
- Nếu sau **vòng 3** vẫn còn lỗi: **DỪNG VÒNG LẶP NGAY** (không lặp vô hạn).
- Báo cáo rõ cho người dùng: danh sách lỗi chưa giải quyết được, vòng nào đã thử sửa gì, và đề nghị người dùng bổ sung ngữ cảnh/quyết định.

### Bước 5 — Xuất báo cáo chuẩn
Điền bộ test case đã pass validator vào đúng cấu trúc của `assets/test-case-report-template.md` và trả kết quả cho người dùng.

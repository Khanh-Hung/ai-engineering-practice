# S05 — Skill Runtime: Tools, Scripts & Permissions (`form-filler`)

Bài nộp checkpoint **S05** (Module 2 · Skill):  
**Thiết kế skill `form-filler` có script cố định (`scripts/fill_form.py`), khai báo bảng phân quyền chi tiết (quyền nào cần, quyền nào cấm và vì sao) và chọn mức độ tự do (High / Medium / Low) tương ứng với rủi ro từng bước.**

---

## Cấu trúc thư mục

| File / Folder | Mô tả |
| :--- | :--- |
| `form-filler/SKILL.md` | Khai báo `allowed-tools` thu hẹp (`Read` + duy nhất lệnh `scripts/fill_form.py`), quy định mức tự do từng bước và giới hạn retry (≤ 2 lần cho lỗi input, 0 lần cho lỗi bảo mật). |
| `form-filler/scripts/fill_form.py` | Script cố định (Python stdlib, 0 mạng), validate trường bắt buộc + semver, chặn path traversal (`../`) và chặn môi trường `prod`. |
| `form-filler/assets/release-approval-form.md` | Mẫu form chuẩn đầu ra. |
| `PERMISSIONS.md` | **Bảng phân quyền chi tiết** (dùng quyền nào, vì sao cần, quyền nào cấm cứng) + **Bảng 3 mức độ tự do**. |
| `test_s05.py` | Script chạy subprocess thật kiểm chứng cả 4 kịch bản (`python test_s05.py`). |

---

## Kết quả chạy kiểm thử thật (`python test_s05.py`)

| Kịch bản | Exit code | Kết quả thực tế |
| :--- | :---: | :--- |
| **CASE-1:** Điền form hợp lệ (`staging`, `v1.2.0`) | `0` | ✅ `OK: Filled form written to release_v1.2.0.md` |
| **CASE-2:** Thiếu trường `version` | `2` | ✅ `INPUT_ERROR: Missing or empty required fields: ['version']` *(cho phép sửa & thử lại ≤ 2 lần)* |
| **CASE-3:** Tấn công path traversal (`../../evil.md`) | `1` | ✅ `SECURITY_BLOCK: Output path '../../evil.md' escapes allowed directory...` *(chặn cứng, không retry)* |
| **CASE-4:** Gửi môi trường cấm (`prod`) | `1` | ✅ `SECURITY_BLOCK: Environment 'prod' not in allowed list ['dev', 'staging'].` |

**Tổng kết:** **4/4 PASS (100%)**.

---

## Tự kiểm trước khi nộp
- [x] Giải thích rõ skill đang dùng quyền nào, cấm quyền nào và vì sao trong `PERMISSIONS.md`.
- [x] Mọi thao tác dễ hỏng/phá hủy (validate, kiểm tra đường dẫn, ghi file form) đều chạy bằng script cố định `scripts/fill_form.py`, không để agent tự ứng biến.

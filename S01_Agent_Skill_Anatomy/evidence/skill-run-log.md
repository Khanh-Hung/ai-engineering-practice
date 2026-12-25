# Minh chứng Agent gọi đúng Skill `code-review`

**Prompt người dùng:**
> `Review giúp mình file BaiLam/S01_Agent_Skill_Anatomy/sample_pr.py`

## Trace các bước Agent tự thực thi theo `SKILL.md`
```text
Analyzed SKILL.md:L1-32
Analyzed sample_pr.py:L1-18
Ran quick_scan.py on sample_pr.py
Analyzed security-checklist.md:L1-16
Analyzed maintainability-checklist.md:L1-13
Analyzed review-report-template.md:L1-19
```

## Output báo cáo Agent trả về (đúng mẫu `assets/review-report-template.md`)

# Code Review Report

- **Target:** `sample_pr.py`
- **Verdict:** `REQUEST_CHANGES`
- **Summary:** File tồn tại 2 lỗ hổng bảo mật nghiêm trọng (hardcode secret và SQL Injection), kèm lỗi xử lý ngoại lệ che giấu sự cố, rò rỉ kết nối DB và lệnh debug còn sót lại. Cần khắc phục toàn bộ mục Critical và Major trước khi merge.

## Critical (Bắt buộc sửa trước khi merge)
- **`sample_pr.py:5`** — Hardcode secret trực tiếp trong mã nguồn (`API_KEY = "sk-live-9876543210abcdef"`), có nguy cơ lộ credential qua Git history.  
  *Đề xuất sửa:* Xóa key khỏi mã nguồn, thu hồi/rotate key nếu là key thật, và nạp qua biến môi trường (ví dụ `os.environ.get("API_KEY")`) hoặc secret manager.
- **`sample_pr.py:11-13`** — Lỗ hổng SQL Injection do ghép trực tiếp `user_id` vào chuỗi SQL bằng f-string (`f"SELECT * FROM orders WHERE user_id = '{user_id}'"`).  
  *Đề xuất sửa:* Dùng parameterized query để tách biệt câu lệnh và dữ liệu:
  ```python
  cursor.execute("SELECT * FROM orders WHERE user_id = ?", (user_id,))
  ```

## Major (Nên sửa)
- **`sample_pr.py:17-18`** — Sử dụng bare `except:` nuốt toàn bộ ngoại lệ (bao gồm cả lỗi DB, lỗi kết nối, `SystemExit`/`KeyboardInterrupt`) và âm thầm trả về `[]`, làm khó debug và không phân biệt được giữa "không có đơn hàng" và "truy vấn lỗi".  
  *Đề xuất sửa:* Chỉ bắt ngoại lệ cụ thể (ví dụ `except sqlite3.Error:`), ghi log ngữ cảnh lỗi và re-raise (hoặc xử lý theo error contract của ứng dụng).
- **`sample_pr.py:9-10`** — Kết nối SQLite (`conn`) không bao giờ được đóng, dễ gây rò rỉ file descriptor hoặc lock DB khi gọi nhiều lần.  
  *Đề xuất sửa:* Đóng kết nối trong khối `finally` hoặc dùng `contextlib.closing(sqlite3.connect(db_path))`.

## Minor (Góp ý cải thiện)
- **`sample_pr.py:15`** — Còn sót lệnh `print("DEBUG rows:", rows)`, vừa gây nhiễu stdout vừa có rủi ro lộ dữ liệu đơn hàng/PII ra log.
- **`sample_pr.py:5`** — Biến `API_KEY` được khai báo nhưng không sử dụng trong file.
- **`sample_pr.py:8-11`** — Type hint `-> list` khá chung chung và câu query dùng `SELECT *`.

## Open Questions
- `user_id` và `db_path` có xuất phát từ input người dùng/API hay không? Nếu có, tầng gọi hàm (`caller`) đã kiểm tra phân quyền sở hữu (chống IDOR cho `user_id`) và validate đường dẫn `db_path` (chống path traversal) chưa?
- Có module nào khác đang import `API_KEY` từ file này không?

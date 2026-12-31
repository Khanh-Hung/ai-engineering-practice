# T01 — Tool Schemas (Tra trạng thái Issue)

Bài làm checkpoint **T01** (Module 3 · Tool Calling & MCP):  
**Định nghĩa strict tool schema cho tác vụ tra trạng thái issue (`get_issue_status`, `list_issues_by_assignee`), thực thi vòng `tool_use → validate → tool_result` ở phía host, trả về `is_error: true` kèm gợi ý sửa lỗi rõ ràng và chặn vòng lặp vô hạn.**

---

## Cấu trúc thư mục

| File | Mô tả |
| :--- | :--- |
| `tool_schemas.py` | Định nghĩa 2 tool chuẩn `strict: true` (`additionalProperties: false`, mô tả rõ ràng, regex `^ISS-\d{3,4}$`, giới hạn phân trang `limit` 1–20). |
| `host_runtime.py` | Host runtime kiểm tra schema trước khi chạy, trả `tool_result` có `is_error` + `hint` để model tự sửa, hỗ trợ parallel tool calls và chặn lặp (`REPEAT_LIMIT = 3`). |
| `evidence/tool_call_trace.log` | **Log chạy thật** gồm đủ 7 kịch bản (gọi đúng, gọi sai input → `is_error` → model sửa lại thành công, không tìm thấy issue, gọi nhầm tên tool không tồn tại, gọi song song 2 tool, và chặn vòng lặp). |

---

## Cách chạy kiểm tra cục bộ

```bash
python host_runtime.py
```

## Tóm tắt kết quả chạy thật (`evidence/tool_call_trace.log`)

| Kịch bản | Kết quả | `is_error` | Ghi chú |
| :--- | :---: | :---: | :--- |
| 1. Gọi đúng `get_issue_status("ISS-101")` | ✅ PASS | `false` | Trả về trạng thái `in_review`, priority, assignee, history |
| 2. Gọi sai format `"101"` + dư trường `extra_field` | ✅ PASS | `true` | Trả `SCHEMA_VALIDATION_ERROR` + `hint` mẫu `"ISS-101"` |
| 3. Model đọc `is_error` và tự sửa thành `"ISS-101"` (lần 1/2) | ✅ PASS | `false` | Thành công ngay sau khi sửa đúng schema |
| 4. Tra issue không tồn tại `"ISS-999"` | ✅ PASS | `true` | Trả `ISSUE_NOT_FOUND` + gợi ý gọi `list_issues_by_assignee` |
| 5. Model bịa tên tool `delete_all_issues` | ✅ PASS | `true` | Host chặn ngay ở bước validate, liệt kê danh sách tool hợp lệ |
| 6. Gọi song song 2 tool trong 1 lượt | ✅ PASS | `false` | Xử lý độc lập `call_06a` và `call_06b` |
| 7. Lặp cùng 1 lệnh lỗi 3 lần liên tiếp | ✅ PASS | `true` | Host ngắt bằng `LOOP_LIMIT_EXCEEDED` ở lần thứ 3 |

## Tự kiểm trước khi nộp
- [x] Mô tả tool rõ ràng, input được validate chặt theo strict schema (`additionalProperties: false`).
- [x] Mọi lỗi trả về dạng `is_error: true` kèm `error_code`, `message` và `hint` cụ thể để model tự sửa được.

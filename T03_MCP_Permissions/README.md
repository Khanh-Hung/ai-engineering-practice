# T03 — MCP Permissions (Connector chỉ đọc từ chối lệnh xóa)

Bài làm checkpoint **T03** (Module 3 · Tool Calling & MCP):  
**Thiết lập phân quyền 2 lớp ở Host (`deny > ask > allow`) và Server (OAuth 2.1 audience binding + scope theo từng tool), chứng minh connector chỉ đọc chặn cứng lệnh xóa/ghi trái phép và không lộ bất kỳ token nào trong trace.**

---

## 1. Cấu trúc thư mục

| File | Mô tả |
| :--- | :--- |
| `permissions_policy.json` | File cấu hình quyền: luật `deny > ask > allow` ở Host, cấu hình OAuth 2.1 (`expected_audience`, `tool_required_scopes`) ở Server và chính sách retry theo loại lỗi. |
| `secure_mcp_gateway.py` | Code thực thi kiểm tra quyền 2 lớp (Host + Server), tự động ẩn token (`[REDACTED_CREDENTIAL]`) trước khi ghi trace và chạy bộ 6 test bảo mật + quét rò rỉ credential. |
| `evidence/permission_audit_trace.log` | **Log chạy thật** chứng minh chặn lệnh `delete_issue`, chặn ghi trái scope, chặn token passthrough và **0 credential lọt vào trace**. |

---

## 2. Mô hình đe dọa & Quyền hạn (Threat Model)

1. **Nguyên tắc quyền tối thiểu (Least Privilege):**
   - Connector chỉ đọc chỉ được cấp scope `issues:read`.
   - Host áp dụng thứ tự ưu tiên cứng **`deny > ask > allow`**:
     - `allow`: `search_issues`, `get_issue`
     - `ask`: `create_issue`, `add_comment` (dừng hỏi người duyệt)
     - `deny`: `delete_issue`, `drop_project`, `export_secrets` (chặn cứng, mặc định từ chối tool lạ).
2. **Chống Confused-Deputy & Token Passthrough (OAuth 2.1):**
   - Server kiểm tra `aud == "mcp://issue-connector.internal"` — từ chối mọi token cấp cho dịch vụ khác (không truyền tiếp token tùy tiện).
   - Kể cả khi Host bị cấu hình nhầm cho qua `ask`, Server vẫn kiểm tra `issues:write` và chặn token chỉ có `issues:read` (TEST-4).
3. **Chính sách Retry theo loại lỗi:**
   - Lỗi quyền / xác thực (`PERMISSION_DENIED`, `INVALID_AUDIENCE`, `INSUFFICIENT_SCOPE`): `retryable: false` — **không tự retry**, báo leo thang ngay.
   - Lỗi tạm thời (429/5xx): backoff + jitter tối đa 3 lần; lỗi validate input: tối đa 2 lần qua `is_error`.

---

## 3. Kết quả chạy thật (`python secure_mcp_gateway.py`)

| Ca kiểm thử | Kết quả | Tầng chặn |
| :--- | :---: | :--- |
| **TEST-1:** `get_issue("ISS-101")` với token `issues:read` | ✅ `ALLOWED` | `server_exec` |
| **TEST-2:** `delete_issue("ISS-101")` | ✅ `DENIED` (`PERMISSION_DENIED`, `retryable: false`) | `host_policy` |
| **TEST-3:** `create_issue` chưa có người duyệt | ✅ `PENDING_APPROVAL` | `host_hitl` |
| **TEST-4:** `create_issue` đã bấm duyệt nhưng token chỉ có `issues:read` | ✅ `DENIED` (`INSUFFICIENT_SCOPE`) | `server_oauth` |
| **TEST-5:** Gửi token sai `aud` (`billing-api` → `issue-connector`) | ✅ `DENIED` (`INVALID_AUDIENCE`) | `server_oauth` |
| **TEST-6:** Gọi tool lạ `run_shell_cmd` ngoài danh sách | ✅ `DENIED` (`PERMISSION_DENIED`) | `host_policy` |
| **Credential Leak Scan:** Quét toàn bộ file trace | ✅ **0 token lọt vào trace** (`[REDACTED_CREDENTIAL]`) | `redact_secrets` |

## 4. Tự kiểm trước khi nộp
- [x] Chỉ cấp quyền tối thiểu (`issues:read`), có đủ luật `allow` / `ask` / `deny` với thứ tự ưu tiên `deny > ask > allow`.
- [x] Test gọi bị từ chối đạt 100% và đã tự động kiểm tra **0 token xuất hiện trong trace**.

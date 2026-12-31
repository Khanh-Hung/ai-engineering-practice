# G3 Tool Calling & MCP — DoD Evidence (Đủ 7/7 mục)

Thư mục bổ sung bằng chứng chạy thật cho các mục nâng cao (Mục 4, 6, 7) của bảng DoD Checklist `G3 Tool Calling, MCP`, giữ nguyên độc lập với `T01`, `T02`, `T03`.

## Bảng đối chiếu đủ 7 mục DoD (`G3`)

| Mục | Nội dung yêu cầu | Link / File bằng chứng |
| :---: | :--- | :--- |
| **1 (`T01`)** | Tool schemas rõ tên, mô tả, kiểu input và lỗi hành động được | [`../T01_Tool_Schemas/`](../T01_Tool_Schemas) |
| **2 (`T02`)** | Cấu hình MCP server, giải thích Host/Client/Server, transports & primitives | [`../T02_MCP_Architecture/`](../T02_MCP_Architecture) |
| **3 (`T03`)** | Threat model connector và demo từ chối lệnh trái phép | [`../T03_MCP_Permissions/`](../T03_MCP_Permissions) |
| **4** | Đo tool-selection accuracy & argument validity trên tập có nhãn (12 câu) | [`04_tool_selection_eval.py`](./04_tool_selection_eval.py) & [`04_labelled_queries.json`](./04_labelled_queries.json) |
| **5 (`AG 03`)** | Trả từng `tool_result` khớp `tool_use_id`, gom parallel results, lỗi qua `is_error` | [`../T01_Tool_Schemas/host_runtime.py`](../T01_Tool_Schemas/host_runtime.py) |
| **6 (`AG 04`, `PE 11`)** | Thiết kế tool chuẩn agent: 1 tool/intent, phân trang + cắt gọn + ID dễ đọc, `idempotency_key` cho mọi thao tác ghi, chỉ cấp đúng tool cần thiết | [`06_agent_ergonomic_tools.py`](./06_agent_ergonomic_tools.py) |
| **7 (`PE 11`, Claude docs)** | Dùng `tool_choice: auto` (hoặc `none`) với strict tool use trên các model từ chối forced tool choice (Claude Opus 5.5, Sonnet 5.5) | [`07_strict_tool_choice_compat.py`](./07_strict_tool_choice_compat.py) |

## Cách chạy kiểm chứng Mục 4, 6, 7
```bash
python 04_tool_selection_eval.py
python 06_agent_ergonomic_tools.py
python 07_strict_tool_choice_compat.py
```

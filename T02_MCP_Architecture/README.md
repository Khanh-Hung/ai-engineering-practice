# T02 — MCP Architecture (Issue Search MCP Server)

Bài làm checkpoint **T02** (Module 3 · Tool Calling & MCP):  
**Dựng một MCP Server tìm kiếm issue chạy thật theo chuẩn JSON-RPC 2.0 qua `stdio` (`issue_mcp_server.py`), cài đủ cả 3 server primitives (`tools`, `resources`, `prompts`) và kiểm chứng bằng client gọi thật (`mcp_client_demo.py`).**

---

## 1. Kiến trúc Host / Client / Server & Primitives

```text
Host (App AI: Claude Code / Cursor / Antigravity)
  └── MCP Client (quản lý kết nối JSON-RPC 2.0)
        ◄──── stdio (local) hoặc Streamable HTTP (remote) ────►
  MCP Server (`issue_mcp_server.py`)
```

### Phân biệt 3 Server Primitives (cả 3 đều chạy thật trong `issue_mcp_server.py`)
| Primitive | Bản chất | Ai chủ động gọi | Ví dụ trong server này |
| :--- | :--- | :--- | :--- |
| **Tools** | Hàm thực thi thao tác / truy vấn có tham số | Model đề xuất → Host kiểm tra & gọi | `search_issues`, `get_issue` |
| **Resources** | Dữ liệu chỉ đọc (file, schema, thống kê) theo URI | Host / Client đính kèm vào context | `issues://schema`, `issues://stats` |
| **Prompts** | Mẫu prompt dựng sẵn tái sử dụng | Người dùng hoặc Host chọn kích hoạt | `triage_issue(issue_id)` |

*(Client primitives phía ngược lại gồm: `sampling`, `roots`, `elicitation`.)*

### Khi nào dùng `stdio` vs `Streamable HTTP`
| Transport | Khi nào dùng | Lưu ý vận hành quan trọng |
| :--- | :--- | :--- |
| **`stdio`** | Server chạy **cục bộ ngay trên máy người dùng** (khởi chạy dưới dạng subprocess, không mở port mạng, độ trễ thấp). | **Tuyệt đối không `print()` log ra `stdout`** (làm hỏng khung JSON-RPC 2.0); mọi log debug phải ghi ra `stderr`. |
| **`Streamable HTTP`** | Server chạy **từ xa cho cả team/tổ chức dùng chung** qua mạng HTTPS, hỗ trợ streaming (SSE) và scale nhiều client. | Bắt buộc xác thực chuẩn **OAuth 2.1**, giới hạn scope theo tool và ràng buộc audience (chi tiết ở `T03`). |

---

## 2. Cấu trúc thư mục & Cách chạy

| File | Mô tả |
| :--- | :--- |
| `issue_mcp_server.py` | MCP Server JSON-RPC 2.0 qua `stdio` (Python chuẩn, 0 thư viện ngoài), hỗ trợ `initialize`, `tools/*`, `resources/*`, `prompts/*`, log sạch ra `stderr`. |
| `mcp_client_demo.py` | MCP Client thật khởi chạy server qua subprocess `stdio`, thương lượng capability và gọi đủ cả 3 primitive. |
| `mcp_config_example.json` | File cấu hình cắm server này vào Host (Claude Code / Cursor / Antigravity). |
| `evidence/mcp_client_session.log` | **Log phiên chạy thật** của client gọi server (PASS 100%). |

```bash
python mcp_client_demo.py
```

### Ảnh chụp Client gọi Server thực tế
![MCP Client calling Issue Search MCP Server](./evidence/mcp-client-demo.jpg)

## 3. Tự kiểm trước khi nộp
- [x] Phân biệt rõ `tools`, `resources` và `prompts` (và triển khai chạy thật cả 3 trong `issue_mcp_server.py`).
- [x] Giải thích rõ khi nào dùng `stdio` (local subprocess, log ra `stderr`) và khi nào dùng `Streamable HTTP` (remote dùng chung, OAuth 2.1).

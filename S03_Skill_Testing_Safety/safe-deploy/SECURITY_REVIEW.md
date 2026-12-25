# Security & Supply-Chain Review — `safe-deploy`

- **Reviewer:** Khanh-Hung
- **Target:** `safe-deploy/scripts/deploy_check.py`

## Checklist kiểm duyệt script & thư viện đi kèm
- [x] **Dependencies:** Chỉ dùng Python standard library (`argparse`, `json`, `re`, `sys`) — **0 thư viện ngoài**, không có rủi ro supply-chain.
- [x] **Command Injection:** Không gọi `os.system`, `subprocess(..., shell=True)`, `eval`, hay `exec`.
- [x] **Environment Allow-list:** Chặn cứng mọi môi trường ngoài `{"dev", "staging"}` bằng mã thoát `1` và đánh dấu `"retryable": false` (ngăn agent tự retry thao tác bị cấm).
- [x] **Input Validation:** Bắt buộc `release_tag` khớp regex `^v\d+\.\d+\.\d+$`, trả thông báo lỗi rõ ràng (`"retryable": true`, tối đa 2 lần sửa).
- [x] **Least Privilege:** Script không mở kết nối mạng tới production, không đọc biến môi trường bí mật, mặc định chạy chế độ dry-run an toàn.

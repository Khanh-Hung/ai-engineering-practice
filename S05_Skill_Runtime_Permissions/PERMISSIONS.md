# Bảng Quyền & Mức Độ Tự Do — `form-filler`

## 1. Bảng phân quyền (Least Privilege)

| Công cụ / Quyền | Trạng thái | Phạm vi cụ thể | Vì sao cần / Vì sao cấm |
| :--- | :---: | :--- | :--- |
| **`Read`** | ✅ Cho phép | Đọc `SKILL.md`, `assets/release-approval-form.md` và file JSON đầu vào | Cần đọc mẫu form và dữ liệu người dùng cung cấp để kiểm tra đủ trường trước khi chạy script. |
| **`Bash (chỉ 1 script cố định)`** | ✅ Cho phép | `python scripts/fill_form.py --data ... --out ...` | Chạy thao tác điền & ghi file theo logic cố định 100%, chỉ đưa `stdout`/`stderr` ngắn vào context, không để agent tự chế lệnh shell. |
| **Ghi file trong `output/`** | ✅ Cho phép *(qua script)* | Chỉ bên trong `form-filler/output/` | Giới hạn thư mục đích và chặn path traversal (`../`) ngay trong code để không ghi đè file hệ thống hay mã nguồn. |
| **Kết nối mạng (`WebFetch` / `curl` / HTTP)** | ❌ Cấm cứng | Không có quyền mạng | Skill chỉ sinh file form cục bộ; chặn mạng cắt đứt hoàn toàn nguy cơ tuồn dữ liệu ra ngoài hoặc gọi nhầm API production. |
| **Lệnh shell phá hủy (`rm`, `ssh`, `kubectl`, `git push`)** | ❌ Cấm cứng | Không nằm trong `allowed-tools` | Không liên quan đến nhiệm vụ điền form; tuân thủ nguyên tắc quyền tối thiểu (least privilege). |
| **Ghi trực tiếp môi trường `prod`** | ❌ Cấm cứng | Allow-list chỉ cho `dev`, `staging` | Ngăn tạo form phê duyệt nhầm cho môi trường production mà không qua quy trình kiểm soát riêng. |

## 2. Mức độ tự do (Degree of Freedom) theo rủi ro

| Bước trong quy trình | Mức độ tự do | Cách triển khai | Lý do chọn mức này |
| :--- | :---: | :--- | :--- |
| Tóm tắt nội dung thay đổi (`change_summary`) | **Cao (High)** | Chỉ dẫn bằng lời trong `SKILL.md` | Văn phong tóm tắt linh hoạt, nhiều cách diễn đạt đều hợp lệ. |
| Chuẩn bị JSON đầu vào 5 trường | **Trung bình (Medium)** | Khung tham số chuẩn có kiểm tra schema | Cần đúng tên trường nhưng giá trị thay đổi theo từng lần release. |
| Validate dữ liệu, kiểm tra đường dẫn & ghi file form | **Thấp (Low)** | Script cố định `scripts/fill_form.py` (không cho agent tự viết lại) | Thao tác dễ hỏng format hoặc gây ghi đè sai chỗ; dùng code cố định đảm bảo chính xác 100% và an toàn. |

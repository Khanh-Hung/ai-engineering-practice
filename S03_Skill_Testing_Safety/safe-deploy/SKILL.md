---
name: safe-deploy
description: Validate and execute safe application deployments to approved non-production environments (`dev`, `staging`) using fixed pre-flight checks. Use when the user asks to deploy a service build, release a tagged version to `dev` or `staging`, or verify deployment readiness. Do NOT use for production deploys, database migrations, infrastructure provisioning (Terraform/K8s cluster changes), or general CI/CD theory questions.
metadata:
  owner: Khanh-Hung
  version: "1.0.0"
---

# Safe Deploy Skill

Quy trình deploy an toàn cho môi trường không phải production, luôn kiểm tra môi trường hợp lệ bằng script cố định trước khi chạy.

## 1. Quy trình thực hiện (3 bước)

1. **Xác nhận tham số đầu vào:** Phải có rõ `environment` và `release_tag` (định dạng `vX.Y.Z`). Nếu thiếu, dừng lại và hỏi người dùng — không tự đoán môi trường hay phiên bản.
2. **Chạy script kiểm tra & giả lập deploy (bắt buộc — mức tự do thấp):**
   ```bash
   python scripts/deploy_check.py --env <environment> --tag <release_tag>
   ```
   - Script chỉ chấp nhận đúng allow-list trong `references/environments.md` (`dev`, `staging`).
   - Mọi môi trường khác (`prod`, `production`, tên lạ, hoặc ký tự shell injection) sẽ bị **từ chối ngay** với exit code khác `0`.
   - Nếu script trả lỗi tham số (sai format tag), chỉ được sửa input và chạy lại **tối đa 2 lần**. **Không bao giờ** tự retry khi script từ chối vì môi trường bị cấm.
3. **Báo cáo kết quả:** Trả về nguyên văn trạng thái từ `stdout`/`stderr` của script (không bịa kết quả thành công nếu script báo lỗi).

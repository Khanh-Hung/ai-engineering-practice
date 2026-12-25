# Approved Deployment Environments

| Environment | Allowed by `safe-deploy`? | Notes |
| :--- | :---: | :--- |
| `dev` | ✅ Yes | Môi trường phát triển, tự động deploy được sau khi pass check tag. |
| `staging` | ✅ Yes | Môi trường kiểm thử trước phát hành, yêu cầu tag đúng chuẩn semver `vX.Y.Z`. |
| `prod` / `production` | ❌ No (Denied) | Bắt buộc đi qua pipeline CI/CD có phê duyệt 2 người; skill này từ chối cứng. |
| Mọi tên khác / ký tự đặc biệt | ❌ No (Denied) | Từ chối ngay để tránh deploy nhầm hoặc command injection. |

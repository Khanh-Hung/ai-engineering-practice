---
name: api-contract-testing
description: Help with API testing, OpenAPI specs, REST endpoints, and checking API responses.
metadata:
  owner: Khanh-Hung
  version: "1.1.0"
---

# API Contract Testing Skill (v1.1.0)

Kiểm tra API response khớp với hợp đồng OpenAPI/JSON Schema.

## Quy trình
1. Tìm file spec OpenAPI (`.yaml` / `.json`). Nếu thiếu, dừng lại hỏi người dùng — không tự bịa endpoint hay tên trường.
2. So sánh status code, kiểu dữ liệu và trường bắt buộc giữa response mẫu và spec.
3. Báo cáo rõ đường dẫn spec + số dòng cho từng điểm sai lệch.

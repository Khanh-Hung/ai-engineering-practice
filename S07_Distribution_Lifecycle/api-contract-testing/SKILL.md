---
name: api-contract-testing
description: Validate HTTP API responses, OpenAPI/Swagger specs, JSON Schemas, and Pact contracts for breaking changes and schema violations before release. Use when the user asks to check, validate, audit, or compare an OpenAPI `.yaml`/`.json`, Swagger spec, JSON Schema, or Pact contract against API responses. Do NOT use for explaining REST/GraphQL theory, writing new API endpoints, generating specs from scratch, running load tests, or debugging network 502 timeouts.
metadata:
  owner: Khanh-Hung
  version: "1.2.0"
---

# API Contract Testing Skill (v1.2.0)

Kiểm tra API response và hợp đồng OpenAPI / JSON Schema / Pact để phát hiện breaking changes trước khi phát hành.

## Quy trình
1. Xác nhận file spec (`openapi.yaml`, `swagger.json`, `contract.json`). Nếu thiếu file spec, **dừng lại và hỏi người dùng** — không tự bịa endpoint hay tên trường.
2. Đối chiếu status code, kiểu dữ liệu, trường bắt buộc và tương thích ngược (breaking field removals / type changes).
3. Với mỗi lỗi phát hiện, trích dẫn rõ **đường dẫn file spec + số dòng** để team dễ review.
4. Nếu có vòng kiểm tra → sửa spec/payload, giới hạn tối đa **3 vòng** trước khi báo cáo tổng hợp.

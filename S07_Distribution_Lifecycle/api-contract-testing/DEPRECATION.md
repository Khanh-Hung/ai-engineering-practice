# Deprecation & Lifecycle Policy — `api-contract-testing`

- **Owner:** `@Khanh-Hung`
- **Distribution:** Project-level skill trong repo (`.claude/skills/` hoặc `.agents/skills/`), mọi thay đổi bắt buộc qua Pull Request + kết quả eval pass ≥ 90% Precision & Recall.
- **Deprecation Policy:** Khi phát hành phiên bản mới cải thiện rõ rệt trên bộ eval, phiên bản cũ được đánh dấu `Deprecated` trong tối thiểu 30 ngày trước ngày ngừng hỗ trợ (`Sunset Date`).

| Version | Status | Release Date | Deprecation Date | Sunset (Removal) Date | Replacement |
| :--- | :--- | :---: | :---: | :---: | :--- |
| `1.2.0` | **Active (Current)** | 2026-12-25 | — | — | — |
| `1.1.0` | **Deprecated** | 2026-12-20 | 2026-12-25 | 2027-01-31 | Upgrade to `1.2.0` |

---

## Hướng dẫn migrate từ `v1.1.0` → `v1.2.0` (trước ngày `2027-01-31`)

1. **Cập nhật skill mới nhất:** Kéo nhánh `main` sau khi PR được merge và đồng bộ thư mục `api-contract-testing/` vào `.claude/skills/` hoặc `.agents/skills/` (kiểm tra `metadata.version: "1.2.0"` trong `SKILL.md`).
2. **Điều chỉnh cách gọi (nếu workflow cũ dựa vào trigger rộng):** `v1.2.0` chỉ tự kích hoạt khi có tác vụ đối chiếu contract/schema (OpenAPI, Swagger, JSON Schema, Pact) và sẽ **im lặng** với câu hỏi lý thuyết REST/GraphQL, viết endpoint mới hoặc load test. Nếu cần dùng cho trường hợp ngoại lệ, hãy gọi tường minh theo tên skill `api-contract-testing`.
3. **Chuẩn bị sẵn file spec đầu vào:** `v1.2.0` dừng hỏi khi thiếu file spec thay vì tự đoán endpoint, và dừng tối đa sau 3 vòng kiểm tra–sửa.
4. **Xác nhận sau nâng cấp:** Chạy `python eval_release.py` và kiểm tra kết quả `Version: 1.2.0` + `Release Gate: PASS`.

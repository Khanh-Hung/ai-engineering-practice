# Deprecation & Lifecycle Policy — `api-contract-testing`

- **Owner:** `@Khanh-Hung`
- **Distribution:** Project-level skill trong repo (`.claude/skills/` hoặc `.agents/skills/`), mọi thay đổi bắt buộc qua Pull Request + kết quả eval pass ≥ 90% Precision & Recall.
- **Deprecation Policy:** Khi phát hành phiên bản mới cải thiện rõ rệt trên bộ eval, phiên bản cũ được đánh dấu `Deprecated` trong tối thiểu 30 ngày trước ngày ngừng hỗ trợ (`Sunset Date`).

| Version | Status | Release Date | Deprecation Date | Sunset (Removal) Date | Replacement |
| :--- | :--- | :---: | :---: | :---: | :--- |
| `1.2.0` | **Active (Current)** | 2026-12-25 | — | — | — |
| `1.1.0` | **Deprecated** | 2026-12-20 | 2026-12-25 | 2027-01-31 | Upgrade to `1.2.0` |

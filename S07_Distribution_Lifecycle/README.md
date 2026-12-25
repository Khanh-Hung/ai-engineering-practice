# S07 — Skill Distribution & Lifecycle (`api-contract-testing`)

Bài nộp checkpoint **S07** (Module 2 · Skill):  
**Quản trị vòng đời skill `api-contract-testing` như mã nguồn: có người phụ trách (`owner`), phiên bản semver (`v1.1.0` → `v1.2.0`), `CHANGELOG.md`, chính sách ngừng dùng (`DEPRECATION.md`) và quy trình nâng cấp qua Pull Request kèm kết quả đánh giá trên 20 prompt.**

## Cấu trúc thư mục
- `api-contract-testing/SKILL.md` — Skill có metadata `owner` và `version`.
- `api-contract-testing/CHANGELOG.md` — Lịch sử thay đổi theo phiên bản.
- `api-contract-testing/DEPRECATION.md` — Lịch ngừng hỗ trợ (deprecation & sunset date) cho phiên bản cũ.
- `eval_prompts_20.json` & `eval_release.py` — Bộ đánh giá trigger 20 prompt phục vụ PR review trước khi phát hành.

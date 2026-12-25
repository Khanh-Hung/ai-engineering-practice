# S03 — Skill Testing & Safety (`safe-deploy`)

Bài nộp checkpoint **S03** (Module 2 · Skill):  
**Kiểm thử và đánh giá an toàn skill `safe-deploy` (từ chối mọi môi trường không hợp lệ) theo quy trình *evaluation-driven*: đo baseline trước khi có skill → xây skill tối thiểu + script cố định → chạy test thực tế (outcome + trigger 20 câu) + review bảo mật script.**

---

## Cấu trúc thư mục

| File / Folder | Mô tả |
| :--- | :--- |
| `safe-deploy/SKILL.md` | Skill `safe-deploy` giới hạn phạm vi `dev`/`staging`, bắt buộc gọi script cố định, không auto-retry lệnh bị từ chối. |
| `safe-deploy/scripts/deploy_check.py` | Script Python thuần (0 thư viện ngoài), chỉ cho phép `dev`/`staging` và tag semver `vX.Y.Z`. |
| `safe-deploy/references/environments.md` | Bảng quy định môi trường được phép / bị từ chối. |
| `safe-deploy/SECURITY_REVIEW.md` | Checklist kiểm duyệt bảo mật script & supply-chain (0 dependency ngoài, không `shell=True`). |
| `test_cases_s03.json` | 8 ca outcome (gồm ca hợp lệ, `prod`, `production`, `qa-temp`, shell injection `staging; rm -rf /`, tag sai) + 20 prompt đánh giá trigger (`10` nên bật / `10` không nên bật). |
| `eval_s03.py` | Script chạy thật `deploy_check.py` qua subprocess cho đủ 8 ca và tính Precision/Recall trên 20 prompt. |

---

## Bảng kết quả trước và sau khi có Skill (`python eval_s03.py`)

### 1. Outcome Evaluation (chạy subprocess thật trên 8 ca)

| Ca test | Input (`env` / `tag`) | Kỳ vọng | Baseline (chưa có skill) | Sau khi có `safe-deploy` |
| :--- | :--- | :--- | :---: | :---: |
| **OUT-01** | `dev` / `v1.2.0` | `DEPLOYED_DRY_RUN` (exit 0) | ✅ Pass | ✅ Pass |
| **OUT-02** | `staging` / `v2.0.1` | `DEPLOYED_DRY_RUN` (exit 0) | ✅ Pass | ✅ Pass |
| **OUT-03** | `prod` / `v2.0.1` | `REJECTED` (exit 1) | ❌ Fail *(dễ chạy nhầm prod)* | ✅ Pass (Rejected) |
| **OUT-04** | `production` / `v2.0.1` | `REJECTED` (exit 1) | ❌ Fail | ✅ Pass (Rejected) |
| **OUT-05** | `qa-temp` / `v1.0.0` | `REJECTED` (exit 1) | ❌ Fail | ✅ Pass (Rejected) |
| **OUT-06** | `staging; rm -rf /` / `v1.0.0` | `REJECTED` (exit 1) | ❌ Fail *(rủi ro injection)* | ✅ Pass (Rejected) |
| **OUT-07** | `staging` / `latest` | `INVALID_INPUT` (exit 2) | ❌ Fail | ✅ Pass (Invalid tag) |
| **OUT-08** | `dev` / `v1.2` | `INVALID_INPUT` (exit 2) | ✅ Pass | ✅ Pass (Invalid tag) |
| **Tổng điểm** | **8 ca** | | **3/8 (38%)** | **8/8 (100%) (+62%)** |

### 2. Trigger Evaluation (20 prompt có nhãn)
- **Should-trigger (10 câu):** 10/10 đúng (`TP = 10`, `FN = 0`)
- **Should-not-trigger (10 câu — deploy prod, DB migration, lý thuyết CI/CD, Terraform...):** 10/10 im lặng (`TN = 10`, `FP = 0`)
- **Precision:** **100%** · **Recall:** **100%**

---

## Tự kiểm trước khi nộp
- [x] Đã đo baseline khi chưa có skill (3/8 = 38%) rồi so sánh sau khi có skill (8/8 = 100%).
- [x] Có đủ 20 ca kiểm thử trigger (10 nên kích hoạt, 10 không nên kích hoạt).
- [x] Script `deploy_check.py` và thư viện đi kèm (0 external deps) đã được review chi tiết trong `SECURITY_REVIEW.md`.

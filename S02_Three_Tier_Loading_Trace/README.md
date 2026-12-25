# S02 — Three-Tier Loading Trace & `SKILL.md` Size Budget

Bằng chứng cho mục **S02** trong bảng DoD Checklist của Module 2 (Skill):  
**Chứng minh cơ chế nạp 3 tầng (*Three-Tier Loading / Progressive Disclosure*) trên lần chạy thật của skill `code-review` và kiểm tra kích thước mọi `SKILL.md` luôn dưới ngưỡng khuyến nghị (`< 500` dòng, `< 5.000` tokens).**

---

## 1. Trace nạp 3 tầng thực tế (`code-review` chạy trên `sample_pr.py`)

Từ log chạy thật tại [`../S01_Agent_Skill_Anatomy/evidence/skill-run-log.md`](../S01_Agent_Skill_Anatomy/evidence/skill-run-log.md):
```text
Tier 1 (Startup):    Chỉ nạp metadata YAML (name + description) -> ~114 tokens
Tier 2 (Activation): Analyzed SKILL.md:L1-32                    -> ~547 tokens (32 dòng)
Tier 3 (On-demand):  Ran quick_scan.py on sample_pr.py          -> chỉ nạp stdout ~115 tokens (không nạp 2.834 ký tự mã nguồn!)
                     Analyzed security-checklist.md:L1-16       -> ~220 tokens
                     Analyzed maintainability-checklist.md:L1-13-> ~184 tokens
                     Analyzed review-report-template.md:L1-19   -> ~146 tokens
```

### Bảng đo thực tế (`python measure_three_tier.py`)

| Tầng nạp | Thời điểm nạp | Nội dung đi vào context | Kích thước thực tế |
| :--- | :--- | :--- | :--- |
| **Tier 1** | Khởi tạo phiên (mọi lúc) | Chỉ `name` + `description` trong YAML frontmatter | `457` ký tự (~`114` tokens) |
| **Tier 2** | Khi task khớp mô tả | Toàn bộ thân `SKILL.md` | `2.187` ký tự (~`547` tokens, `32` dòng) |
| **Tier 3** | Chỉ khi bước làm cần tới | `references/security-checklist.md` | `878` ký tự (~`220` tokens) |
| **Tier 3** | Chỉ khi bước làm cần tới | `references/maintainability-checklist.md` | `738` ký tự (~`184` tokens) |
| **Tier 3** | Khi xuất báo cáo cuối | `assets/review-report-template.md` | `582` ký tự (~`146` tokens) |
| **Tier 3** | Khi chạy script qua shell | **Chỉ `stdout`/`stderr`** của `quick_scan.py` | `461` ký tự (~`115` tokens — **tiết kiệm 2.373 ký tự** mã nguồn script) |

---

## 2. Kiểm tra kích thước `SKILL.md` toàn bộ repo (Ngưỡng: `< 500` dòng, `< 5.000` tokens)

| Skill | Số dòng | Ước lượng tokens | Trạng thái |
| :--- | :---: | :---: | :---: |
| `S01_Agent_Skill_Anatomy/code-review/SKILL.md` | 32 | ~547 | ✅ PASS |
| `S03_Skill_Testing_Safety/safe-deploy/SKILL.md` | 23 | ~394 | ✅ PASS |
| `S04_Description_Trigger_Engineering/jmeter-plan-review/SKILL.md` | 21 | ~403 | ✅ PASS |
| `S05_Skill_Runtime_Permissions/form-filler/SKILL.md` | 24 | ~442 | ✅ PASS |
| `S06_Workflows_Feedback_Loops/test-case-generator/SKILL.md` | 47 | ~682 | ✅ PASS |
| `S07_Distribution_Lifecycle/api-contract-testing/SKILL.md` | 16 | ~140 | ✅ PASS |

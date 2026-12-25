# S06 — Skill Instructions: Workflows & Feedback Loops (`test-case-generator`)

Bài nộp checkpoint **S06** (Module 2 · Skill):  
**Thiết kế phần thân `SKILL.md` cho skill sinh test case (`test-case-generator`) gồm checklist 5 bước theo thứ tự, 2 điểm ra quyết định rõ ràng, vòng lặp `validate → fix → re-validate` bị chặn cứng tối đa 3 vòng và mẫu báo cáo cố định trong `assets/`.**

---

## Cấu trúc thư mục

| File / Folder | Mô tả |
| :--- | :--- |
| `test-case-generator/SKILL.md` | Quy trình 5 bước có checklist, Decision Point 1 (thiếu yêu cầu → dừng hỏi), vòng lặp kiểm tra–sửa tối đa 3 vòng, Decision Point 2 (chạm trần 3 vòng → dừng & báo lỗi). |
| `test-case-generator/scripts/validate_test_cases.py` | Script kiểm tra chặt JSON schema, ID duy nhất và độ phủ (`positive` + `negative` + `boundary/security`). |
| `test-case-generator/references/edge-case-patterns.md` | Gợi ý ca biên/bảo mật (chỉ mở khi cần). |
| `test-case-generator/assets/test-case-report-template.md` | Mẫu báo cáo đầu ra chuẩn. |
| `run_feedback_loop_demo.py` | Script chạy thật vòng lặp 3 bước `validate → fix → re-validate` qua subprocess và ghi log. |
| `evidence/feedback-loop-run.log` | **Log chạy thật** thể hiện rõ Vòng 1 (FAIL 3 lỗi) → Vòng 2 (FAIL 1 lỗi) → Vòng 3 (PASS & xuất báo cáo). |
| `evidence/final_report.md` | Báo cáo QA test case cuối cùng sinh từ template sau khi pass ở Vòng 3. |

---

## Tóm tắt log chạy thật có vòng sửa lỗi (`evidence/feedback-loop-run.log`)

- **Vòng 1/3 (`exit_code=1`):** `validate_test_cases.py` bắt 3 lỗi: `TC-02` trống `expected_result`, trùng ID `TC-02`, và thiếu ca `boundary`/`security`.
- **Vòng 2/3 (`exit_code=1`):** Đã sửa trùng ID thành `TC-03` và điền `expected_result`, còn 1 lỗi thiếu ca `boundary`/`security`.
- **Vòng 3/3 (`exit_code=0`):** Bổ sung `TC-04` (`boundary` — link hết hạn ở 15 phút 1 giây) → **`VALIDATION_PASS (4 test cases, categories=['boundary', 'negative', 'positive'])`** → xuất báo cáo vào `evidence/final_report.md`.

---

## Tự kiểm trước khi nộp
- [x] Có 5 bước theo thứ tự rõ ràng và 2 điểm ra quyết định (`Decision Point 1` & `Decision Point 2`).
- [x] Vòng kiểm tra rồi sửa có giới hạn cứng **tối đa 3 vòng** (và quy định rõ cách báo cáo khi chạm trần), kèm log chạy thật có vòng sửa lỗi.

# P02 — Few-shot Examples

Bài nộp checkpoint **P02** (Module 1 · Prompting):  
**Phân loại Bug Report thành JSON chuẩn hóa bằng Few-shot Examples, đánh giá trên tập Holdout cố định và so sánh 2 phiên bản prompt (`v1` Zero-shot vs `v2` Few-shot + Step-by-step).**

---

## Cấu trúc thư mục

| File | Mô tả |
| :--- | :--- |
| `prompt_v1_zero_shot.md` | **Phiên bản v1 (Baseline):** Zero-shot prompt chỉ có mô tả cơ bản + schema, chưa có `<examples>` và chưa có quy tắc ranh giới. |
| `prompt_v2_few_shot.md` | **Phiên bản v2 (Cải tiến):** Tách 5 ví dụ đa dạng trong `<examples>` (độc lập với `<instructions>`, khớp 100% schema), bổ sung quy trình suy luận 4 bước (step-by-step), ràng buộc có lý do và Re-prompt Template (tối đa 2 lần). |
| `schema.json` | JSON Schema (`additionalProperties: false`) quy định chặt enum và các trường bắt buộc. |
| `holdout_dataset.json` | **Tập holdout cố định gồm 10 bug reports** (`BUG-101` → `BUG-110`, song ngữ EN/VI, hoàn toàn không trùng với 5 ví dụ few-shot). |
| `outputs_v1_zero_shot.json` | Kết quả phân loại của phiên bản `v1` trên tập holdout. |
| `outputs_v2_few_shot.json` | Kết quả phân loại của phiên bản `v2` trên tập holdout. |
| `eval_p02.py` | Script Python kiểm tra chống data leakage, validate 5 ví dụ few-shot, validate strict schema + `evidence_quote` nguyên văn và xuất bảng so sánh `v1` vs `v2`. |

---

## Bảng so sánh 2 phiên bản trên tập Holdout cố định (10 mẫu)

Chạy kiểm tra tự động:
```bash
python eval_p02.py
```

| Metric | v1 (Zero-shot) | v2 (Few-shot + Step-by-step) | Cải thiện (Delta) |
| :--- | :---: | :---: | :---: |
| **Schema + Grounded Quote Valid** | 9/10 (90%) | **10/10 (100%)** | +10% |
| **Category Accuracy** | 6/10 (60%) | **10/10 (100%)** | +40% |
| **Severity Accuracy** | 8/10 (80%) | **10/10 (100%)** | +20% |
| **Assigned Team Accuracy** | 5/10 (50%) | **10/10 (100%)** | +50% |
| **Needs-More-Info Accuracy** | 9/10 (90%) | **10/10 (100%)** | +10% |
| **Full Exact Match (tất cả tiêu chí)** | 5/10 (50%) | **10/10 (100%)** | **+50%** |

### Phân tích lỗi của `v1` được `v2` khắc phục
1. **Nhầm feature request thành bug (`BUG-106`):** `v1` phân loại yêu cầu thêm Dark Mode thành `ui_ux / medium / frontend`. Nhờ ví dụ `EX-4` và bước 1 trong `v2`, model nhận diện đúng `not_a_bug / low / product_triage`.
2. **Đoán mò trên báo cáo mơ hồ (`BUG-107`):** `v1` tự đoán `performance / medium / sre_infra` dù người dùng chỉ viết *"hệ thống chạy cứ sao sao ấy"*. Nhờ ví dụ `EX-5` và ràng buộc abstention, `v2` trả về `unknown` + `needs_more_info: true`.
3. **Lệch ranh giới `data_integrity` vs `backend_api` (`BUG-102`, `BUG-108`) & định tuyến team (`BUG-103`):** `v1` gom hết lỗi trừ tiền trùng / lệch ngày CSV về `backend_api` và đẩy lỗi query 18s về `backend`. Quy trình 4 bước theo *root impact* + bảng mapping team của `v2` giúp phân loại chính xác 100%.
4. **Dư key & trích dẫn tự diễn đạt lại (`BUG-108`):** `v1` tự thêm field `extra_note` và tự viết lại `evidence_quote` không khớp nguyên văn. `v2` giữ strict schema và exact-match quote 10/10.

---

## Đối chiếu tiêu chí P02 & Evaluation Gateway
- [x] **3–5 ví dụ đa dạng trong `<examples>`**, tách biệt khỏi `<instructions>`, 100% đúng hệt định dạng JSON output (`EX-001` → `EX-005` đã được `eval_p02.py` kiểm tra pass).
- [x] **Tập holdout cố định (10 mẫu)** tách hoàn toàn khỏi ví dụ few-shot (0 data leakage).
- [x] **Bảng so sánh định lượng ≥ 2 phiên bản** (`v1` Zero-shot vs `v2` Few-shot + Step-by-step), chứng minh cải thiện rõ (+50% Full Exact Match).
- [x] **Schema validity ≥ 90%** (đạt 10/10 = 100%), có cơ chế trả lời `unknown` + `needs_more_info: true` kèm trích dẫn nguyên văn và Re-prompt Template giới hạn ≤ 2 lần.

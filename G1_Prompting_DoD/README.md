# G1 Prompting — DoD Evidence (Mục 5 → 10)

Thư mục bổ sung bằng chứng chạy thật cho **Mục 5 → 10** trong bảng DoD Checklist của Module 1 (Prompting), giữ nguyên độc lập với `P01`, `P02`, `P03`.

## Bảng đối chiếu đủ 10 mục DoD

| Mục | Nội dung yêu cầu | File / Thư mục bằng chứng |
| :---: | :--- | :--- |
| **1** | Tách instructions, context, data bằng XML + output contract (`P01`) | [`../P01_Instruction_Context_Design/`](../P01_Instruction_Context_Design) |
| **2** | Bộ few-shot đa dạng + chứng minh cải thiện trên holdout cố định (`P02`) | [`../P02_Few_Shot_Examples/`](../P02_Few_Shot_Examples) |
| **3** | Ma trận ca tấn công injection + tài liệu hóa luật chặn bằng code (`P03`) | [`../P03_Prompt_Robustness/`](../P03_Prompt_Robustness) |
| **4** | Validate structured output bằng schema trước khi dùng tiếp | `validate.py`, `eval_p02.py`, `validator_p03.py` |
| **5** | Thứ tự prompt từ cố định → thay đổi (tận dụng cache), tài liệu dài trước – câu hỏi sau | [`05_cache_friendly_prompt.md`](./05_cache_friendly_prompt.md) |
| **6** | Nêu rõ người đọc, mục đích, độ dài, cách báo thiếu dữ liệu (`unknown`/`none`), lý do ràng buộc & **không hét in hoa** | [`06_clear_instructions_prompt.md`](./06_clear_instructions_prompt.md) |
| **7** | Structured output có escape-hatch (`cannot_extract`) + kiểm tra miền giá trị & luật nghiệp vụ ở code | [`07_structured_output_business_rules.py`](./07_structured_output_business_rules.py) |
| **8** | Chống bịa theo lớp: quote-first, `insufficient_evidence`, theo dõi `abstention rate` song song `accuracy` | [`08_anti_hallucination_eval.py`](./08_anti_hallucination_eval.py) |
| **9** | Chọn độ sâu suy luận theo route bằng effort sweep; chỉ dùng `<thinking>`/`<answer>` khi cần audit trace | [`09_effort_sweep_and_routing.py`](./09_effort_sweep_and_routing.py) |
| **10** | Prompt lưu dạng template có version, strict render (thiếu biến báo lỗi), escape biến user & log `template_id` + `version` + `sha256` | [`10_template_engine.py`](./10_template_engine.py) & [`templates/ticket_summary_v1.2.0.prompt.txt`](./templates/ticket_summary_v1.2.0.prompt.txt) |

## Cách chạy kiểm chứng toàn bộ Mục 7 → 10
```bash
python 07_structured_output_business_rules.py
python 08_anti_hallucination_eval.py
python 09_effort_sweep_and_routing.py
python 10_template_engine.py
```

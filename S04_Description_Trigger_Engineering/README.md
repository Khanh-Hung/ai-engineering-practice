# S04 — Description & Trigger Engineering (`jmeter-plan-review`)

Bài nộp checkpoint **S04** (Module 2 · Skill):  
**Thiết kế `description` chuẩn 3 phần (*làm gì + khi nào dùng + khi nào KHÔNG dùng*) cho skill `jmeter-plan-review`, kiểm thử trên 24 câu hỏi có nhãn (12 nên kích hoạt + 12 phải im lặng) và so sánh với bản mô tả mơ hồ v1.**

---

## Cấu trúc thư mục

| File | Mô tả |
| :--- | :--- |
| `jmeter-plan-review/SKILL.md` | Skill hoàn chỉnh với `description` bản v2 đã tối ưu (≤ 1.024 ký tự, nêu rõ `.jmx`, Thread Group, Sampler, Listener, Assertion và loại trừ lý thuyết / k6 / Locust / chạy prod). |
| `description_v1_vs_v2.md` | So sánh chi tiết `description` bản v1 (quá rộng) vs bản v2 (thu hẹp đúng phạm vi). |
| `trigger_eval_prompts.json` | Danh sách **24 câu hỏi có nhãn** (`Q01`–`Q12` nên kích hoạt; `Q13`–`Q24` phải im lặng gồm lý thuyết load testing, k6, Locust, Gatling, Grafana, chạy trực tiếp production). |
| `eval_triggers.py` | Script chạy đánh giá Precision, Recall, F1 và in bảng kích hoạt từng câu (`python eval_triggers.py`). |

---

## Kết quả chạy `python eval_triggers.py` (24 câu hỏi có nhãn)

| Chỉ số | v1 (Mô tả chung chung) | v2 (Đã tối ưu) |
| :--- | :---: | :---: |
| **True Positives (kích hoạt đúng)** | 7/12 | **12/12** |
| **False Positives (bật nhầm câu không liên quan)** | 7/12 | **0/12** |
| **Precision** | 50.0% | **100.0%** |
| **Recall** | 58.3% | **100.0%** |
| **F1 Score** | 53.8% | **100.0%** |
| **False Positive Rate** | 58.3% | **0.0%** |

### Tóm tắt hành vi trên các câu dễ nhầm
- **Kích hoạt đúng (`Q01`–`Q12`):** Tất cả câu yêu cầu review/audit/tối ưu file `.jmx`, Thread Group, Sampler, View Results Tree, Duration Assertion đều kích hoạt đúng **12/12**.
- **Im lặng hoàn toàn (`Q13`–`Q24`):** Các câu hỏi lý thuyết (*"Explain load testing vs stress testing"*, *"How does Apache JMeter work conceptually?"*), review script công cụ anh em (*k6, Locust, Gatling*), xem Grafana, hay đòi chạy load test lên production đều **im lặng 12/12 (0% bật nhầm)**.

---

## Tự kiểm trước khi nộp
- [x] Mô tả có đủ 3 phần: **làm gì**, **dùng khi nào** (`.jmx`, động từ, danh từ miền), **không dùng khi nào** (lý thuyết, k6/Locust/Gatling, chạy prod).
- [x] Skill im lặng 12/12 với các câu hỏi không liên quan; Precision 100%, Recall 100% trên 24 prompt (vượt ngưỡng ≥ 20 prompt của Evaluation Gateway M2).

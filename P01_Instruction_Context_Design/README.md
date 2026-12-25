# P01 — Instruction & Context Design

Bài nộp checkpoint **P01** (Module 1 · Prompting):  
**Trích xuất Acceptance Criteria từ ticket/meeting note thô ra JSON chuẩn schema.**

## Cấu trúc thư mục

| File | Mô tả |
| :--- | :--- |
| `prompt_p01.md` | Prompt hoàn chỉnh gồm **System Prompt** (tách `<role>`, `<instructions>`, `<constraints>` có lý do, `<output_schema>`, `<example>`) và **User Prompt** (`<ticket>` trước, `<task>` sau). |
| `schema.json` | JSON Schema (`additionalProperties: false`) quy định cấu trúc output. |
| `dataset.json` | 5 ticket mẫu đầu vào (EN/VI, ticket có nhiễu, ticket mơ hồ, ticket mâu thuẫn SLA). |
| `outputs_p01.json` | 5 output JSON mẫu tương ứng với 5 ticket trong `dataset.json`. |
| `validate.py` | Script Python kiểm tra strict schema + exact-match `source_quote`. |

## Cách chạy kiểm tra tự động

```bash
python validate.py outputs_p01.json
```

**Kết quả:**
```text
[PASS] TCK-001
[PASS] TCK-002
[PASS] TCK-003
[PASS] TCK-004
[PASS] TCK-005

Score: 5/5 (100%) — Gateway target: >= 90%
```

## Đối chiếu tiêu chí thiết kế prompt & Evaluation Gateway
- [x] **Tách System vs User turn & thẻ XML**: Tách rõ `<role>`, `<instructions>`, `<constraints>`, `<output_schema>`, `<example>` (System) và `<ticket>`, `<task>` (User).
- [x] **Tài liệu trước – nhiệm vụ sau**: Đặt `<ticket>` trước và `<task>` ở cuối để hạn chế *lost-in-the-middle* với ticket dài/nhiễu (`TCK-004`).
- [x] **Chỉ dẫn khẳng định, kiểm được & có lý do**: 6 ràng buộc đều viết theo dạng khẳng định, có thể kiểm chứng và nêu rõ lý do đằng sau.
- [x] **Schema validity ≥ 90%**: Đạt **5/5 (100%)** với strict schema (`additionalProperties: false`) qua `validate.py`.
- [x] **Groundedness & chống bịa (Abstention)**: Bắt buộc `source_quote` nguyên văn từ `<body>`; cho phép `type: "unknown"` và `status: "needs_clarification"` + `open_questions` khi thiếu/mâu thuẫn thông tin (`TCK-003`, `TCK-005`).
- [x] **Bounded Re-prompt (tối đa 2 lần)**: Có sẵn template re-prompt kèm lỗi cụ thể từ `validate.py` trong mục 3 của `prompt_p01.md` (không gửi lại y hệt prompt cũ).

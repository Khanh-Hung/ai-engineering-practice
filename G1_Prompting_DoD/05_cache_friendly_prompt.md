# Mục 5 — Thứ tự Prompt từ Cố định → Thay đổi (Prompt Caching + Long Doc First)

> **Nguyên tắc áp dụng (`PE 02`, `PE 03`, `PE 14`):**  
> Đặt toàn bộ phần **ổn định (ít thay đổi)** lên đầu để nhà cung cấp LLM tận dụng **Prompt Caching** (giảm chi phí & thời gian phản hồi token đầu tiên); đặt phần **biến thiên theo từng request** ở cuối, trong đó **tài liệu dài đặt trước, câu hỏi/yêu cầu đặt sau** để hạn chế *lost-in-the-middle*.

---

## Phần 1 — Stable Prefix (Cố định → Cacheable giữa mọi request)

```xml
<role>
Bạn là chuyên viên phân tích tài liệu kỹ thuật hỗ trợ đội QA đọc hiểu đặc tả sản phẩm.
</role>

<instructions>
Đọc tài liệu đặc tả trong thẻ <document> và trả lời câu hỏi trong thẻ <question>.
1. Trích dẫn nguyên văn câu liên quan từ <document> trước khi kết luận.
2. Nếu tài liệu không chứa thông tin để trả lời, trả về trạng thái "insufficient_evidence".
</instructions>

<context>
Hệ thống quản lý đơn hàng nội bộ sử dụng chuẩn ISO-8601 cho thời gian và đơn vị tiền tệ VND/USD.
</context>

<examples>
  <example>
    <document>Thời gian giữ giỏ hàng tối đa là 15 phút kể từ lúc thêm sản phẩm đầu tiên.</document>
    <question>Giỏ hàng được giữ tối đa bao lâu?</question>
    <output>{"status": "answered", "quote": "Thời gian giữ giỏ hàng tối đa là 15 phút", "answer": "15 phút."}</output>
  </example>
</examples>
```

---

## Phần 2 — Variable Suffix (Thay đổi theo từng request: Tài liệu dài trước → Câu hỏi & Output Format sau)

```xml
<document>
{{long_specification_document}}
</document>

<question>
{{user_question}}
</question>

<output_format>
Trả về đúng 1 JSON object gồm: {"status": "answered" | "insufficient_evidence", "quote": "string", "answer": "string"}.
</output_format>
```

## Vì sao thứ tự này tối ưu?
1. **Cache hit cao:** `<role>`, `<instructions>`, `<context>`, `<examples>` giữ nguyên 100% giữa hàng nghìn request → đạt prefix cache hit mà không bị phá cache bởi biến đổi ở đầu prompt.
2. **Giảm *lost-in-the-middle*:** Tài liệu dài `<document>` nằm ngay trước `<question>` và `<output_format>`, giúp model tập trung chính xác vào yêu cầu ở cuối.

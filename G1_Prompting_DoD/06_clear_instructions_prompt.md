# Mục 6 — Chỉ dẫn rõ người đọc, mục đích, độ dài, xử lý thiếu dữ liệu & không hét chữ in hoa

> **Nguyên tắc áp dụng (`PE 01`, `PE 04`):**  
> - Xác định rõ **người đọc (reader)**, **mục đích (purpose)** và **độ dài (length)**.  
> - Quy định rõ cách trả về khi thiếu dữ liệu (`"unknown"` hoặc `"none"`).  
> - Nêu rõ **lý do** đằng sau từng ràng buộc.  
> - Sử dụng ngôn ngữ khẳng định, bình tĩnh — **không dùng từ hét in hoa** (không dùng chữ in hoa toàn bộ để ra lệnh).

---

## Prompt mẫu chuẩn (không chứa lệnh in hoa)

```xml
<audience_and_purpose>
Người đọc: kỹ sư trực sự cố (on-call engineer) cần nắm tình hình nhanh trong 30 giây.
Mục đích: tóm tắt biên bản sự cố để quyết định có cần gọi đội hạ tầng hay không.
Độ dài: đúng 3 gạch đầu dòng ngắn, tổng cộng tối đa 120 từ.
</audience_and_purpose>

<instructions>
Dựa duy nhất trên nội dung trong thẻ <incident_note>, điền 3 trường:
- impact: mô tả dịch vụ bị ảnh hưởng. Nếu ghi chú không nêu, ghi "unknown".
- root_cause: nguyên nhân đã xác nhận. Nếu chưa xác định được, ghi "unknown".
- next_action: hành động tiếp theo đã được giao. Nếu chưa có người nhận việc, ghi "none".
</instructions>

<constraints>
1. Giữ tổng độ dài không quá 120 từ.
   Lý do: kỹ sư trực đọc trên điện thoại trong lúc xử lý sự cố nên cần thông tin súc tích.
2. Chỉ sử dụng dữ kiện xuất hiện trực tiếp trong <incident_note>; điền "unknown" hoặc "none" cho mọi mục còn thiếu.
   Lý do: việc tự suy đoán nguyên nhân dễ dẫn đội trực đi điều tra sai hướng và kéo dài thời gian gián đoạn.
3. Trích nguyên văn thời điểm hoặc mã lỗi kèm theo trong dấu ngoặc đơn nếu có.
   Lý do: giúp kỹ sư đối chiếu nhanh với hệ thống giám sát mà không phải mở lại toàn bộ ghi chú gốc.
</constraints>

<incident_note>
{{incident_note}}
</incident_note>
```

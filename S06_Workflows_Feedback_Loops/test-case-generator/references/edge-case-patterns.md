# Edge-Case & Security Patterns (On-Demand Reference)

Chỉ đọc khi cần bổ sung ca biên (`boundary`) hoặc bảo mật (`security`) cho yêu cầu:
- **Boundary:** giá trị = 0, rỗng `""`, vượt đúng 1 đơn vị so với giới hạn tối đa (vd: 10.001 dòng khi giới hạn 10.000), hết hạn đúng mốc thời gian (15 phút 1 giây).
- **Negative:** thiếu trường bắt buộc, sai định dạng email/CSV, lặp thao tác 2 lần liên tiếp.
- **Security:** truy cập không có token (HTTP 401), sai role (HTTP 403), thay đổi ID của người khác (IDOR), chuỗi SQL/XSS trong ô nhập liệu.

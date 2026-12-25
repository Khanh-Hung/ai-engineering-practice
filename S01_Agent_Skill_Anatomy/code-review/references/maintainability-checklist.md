# Maintainability Checklist (Code Review)

Chỉ mở file này khi code có hàm dài, logic rẽ nhánh sâu, hoặc cần cải thiện khả năng bảo trì.

## 1. Cấu trúc & Độ dễ đọc
- [ ] Mỗi hàm làm một nhiệm vụ rõ ràng (cảnh báo nếu hàm dài > 50 dòng hoặc lồng ghép > 3 tầng `if/for`).
- [ ] Tên biến, tên hàm thể hiện đúng ý nghĩa nghiệp vụ; không dùng magic number không giải thích.
- [ ] Không để lại code comment-out, `print()`/`console.log()` debug thừa hoặc `TODO` không có ticket theo dõi.

## 2. Xử lý lỗi & Edge Cases
- [ ] Không nuốt lỗi bằng `except: pass` hoặc `catch (e) {}` trống.
- [ ] Xử lý rõ trường hợp rỗng (`None`/`null`/`[]`), timeout mạng và lỗi dữ liệu đầu vào.
- [ ] Có test hoặc điểm dễ kiểm thử cho logic nghiệp vụ quan trọng.

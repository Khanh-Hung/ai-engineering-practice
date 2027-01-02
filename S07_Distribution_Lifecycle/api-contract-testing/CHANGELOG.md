# Changelog — `api-contract-testing`

Mọi thay đổi của skill đều quản lý theo [Semantic Versioning](https://semver.org/) và phải đi qua PR review kèm kết quả eval.

## [1.2.0] - 2026-12-25
- **Owner:** `@Khanh-Hung`
- **Changed:** Thu hẹp và chuẩn hóa `description` (nêu rõ làm gì + dùng khi nào + không dùng khi nào) để loại bỏ kích hoạt nhầm trên các câu hỏi lý thuyết REST/GraphQL, viết endpoint mới, load test và debug 502.
- **Added:** Bổ sung quy tắc dừng khi thiếu spec (chống bịa endpoint) và trần tối đa 3 vòng kiểm tra–sửa.
- **Deprecated:** Phiên bản `1.1.0` chính thức deprecated từ `2026-12-25` và ngừng hỗ trợ (sunset) vào `2027-01-31` — xem lịch và **hướng dẫn migrate 4 bước** tại `DEPRECATION.md`.
- **Evaluation (`python eval_release.py` trên 20 prompt có nhãn):**
  - `v1.1.0`: TP=10, FP=9 → Trigger Precision **52.6%**, Recall **100.0%** (`FAIL`)
  - `v1.2.0`: TP=10, FP=0 → Trigger Precision **100.0% (+47.4%)**, Recall **100.0%** (`PASS`)

## [1.1.0] - 2026-12-20
- **Owner:** `@Khanh-Hung`
- **Added:** Phiên bản nền `api-contract-testing` hỗ trợ đối chiếu response với OpenAPI/JSON Schema.
- **Known issue:** `description` còn rộng nên kích hoạt nhầm trên nhiều câu hỏi không liên quan (Trigger Precision = 52.6% trên 20 prompt).

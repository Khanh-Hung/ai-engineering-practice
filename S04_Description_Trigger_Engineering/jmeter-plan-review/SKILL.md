---
name: jmeter-plan-review
description: Audit Apache JMeter `.jmx` test plan files for misconfigured Thread Groups, ramp-up spikes, missing Timers, heavy GUI Listeners (e.g. View Results Tree), hardcoded endpoints, and weak Assertions, returning concrete XML/config fixes. Use when the user asks to review, inspect, debug, or optimize a `.jmx` file, JMeter Thread Group, Sampler, Listener, or JMeter test plan. Do NOT use for explaining load-testing theory or concepts, reviewing k6/Locust/Gatling scripts, analyzing Grafana/Prometheus metrics, or executing live load tests against production.
metadata:
  owner: Khanh-Hung
  version: "2.0.0"
---

# JMeter Test Plan Review Skill

Quy trình review file test plan `.jmx` của Apache JMeter trước khi chạy load test.

## Các bước thực hiện
1. Xác nhận người dùng đã cung cấp file `.jmx` hoặc đoạn XML JMeter cụ thể. Nếu chưa có file, dừng lại và hỏi đường dẫn file — không tự bịa cấu trúc `.jmx`.
2. Kiểm tra 5 nhóm lỗi phổ biến:
   - **Thread Group:** ramp-up quá ngắn gây spike giả, số loop/duration không rõ ràng.
   - **Listeners:** để bật `View Results Tree` hoặc `View Results in Table` khi chạy non-GUI (gây tràn RAM).
   - **Timers & Think Time:** thiếu `Constant Timer` / `Uniform Random Timer` khiến tải không sát thực tế.
   - **Parameterization & Endpoints:** hardcode host/port thay vì dùng `HTTP Request Defaults` và `CSV Data Set Config`.
   - **Assertions:** thiếu `Response Assertion` hoặc `Duration Assertion` để phát hiện lỗi ngầm khi HTTP vẫn trả `200`.
3. Trả về danh sách phát hiện kèm tên phần tử trong `.jmx` và đề xuất chỉnh sửa cụ thể.

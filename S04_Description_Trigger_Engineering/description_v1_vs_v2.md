# So sánh Description v1 vs v2 (`jmeter-plan-review`)

## Phiên bản v1 (Chưa tối ưu — dễ kích hoạt nhầm)
```yaml
name: jmeter-plan-review
description: Help with JMeter and load testing tasks, performance testing plans, and troubleshooting.
```
**Vấn đề của v1:**
- Quá chung chung (*"load testing tasks, performance testing plans"*).
- Không chỉ rõ định dạng file (`.jmx`) hay thực thể cụ thể (`Thread Group`, `Sampler`, `Listener`, `Assertion`).
- Không có ranh giới **khi nào KHÔNG dùng** → bật nhầm khi người dùng hỏi lý thuyết load testing, hỏi script k6/Locust, hoặc nhờ giải thích khái niệm JMeter.

---

## Phiên bản v2 (Áp dụng công thức chuẩn S04)
```yaml
name: jmeter-plan-review
description: Audit Apache JMeter `.jmx` test plan files for misconfigured Thread Groups, ramp-up spikes, missing Timers, heavy GUI Listeners (e.g. View Results Tree), hardcoded endpoints, and weak Assertions, returning concrete XML/config fixes. Use when the user asks to review, inspect, debug, or optimize a `.jmx` file, JMeter Thread Group, Sampler, Listener, or JMeter test plan. Do NOT use for explaining load-testing theory or concepts, reviewing k6/Locust/Gatling scripts, analyzing Grafana/Prometheus metrics, or executing live load tests against production.
```
**Cấu trúc 3 phần rõ ràng trong v2:**
1. **Làm gì:** Audit file `.jmx` tìm lỗi cấu hình Thread Group, ramp-up, Timer, Listener nặng RAM, endpoint hardcode, Assertion và đề xuất sửa.
2. **Dùng khi nào:** Có file `.jmx`, hoặc yêu cầu review/inspect/debug/optimize JMeter Thread Group, Sampler, Listener, JMeter test plan.
3. **KHÔNG dùng khi nào:** Hỏi lý thuyết/khái niệm load testing, review script k6/Locust/Gatling (skill anh em gần giống), đọc dashboard Grafana/Prometheus, hoặc chạy load test trực tiếp lên production.

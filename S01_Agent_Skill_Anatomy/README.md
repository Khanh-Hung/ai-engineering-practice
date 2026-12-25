# S01 — Agent Skill Anatomy (`code-review`)

Bài nộp checkpoint **S01** (Module 2 · Skill):  
**Thiết kế hoàn chỉnh một Agent Skill (`code-review`) theo chuẩn 4 thành phần (`SKILL.md`, `references/`, `scripts/`, `assets/`) áp dụng nguyên tắc *progressive disclosure*.**

---

## 1. Cấu trúc thư mục Skill (`code-review/`)

```text
code-review/                        # Tên folder trùng khớp 100% với `name: code-review`
├── SKILL.md                        # Metadata YAML frontmatter (name + description) & quy trình 4 bước
├── references/                     # Chỉ mở nhánh liên quan khi cần (progressive disclosure)
│   ├── security-checklist.md       # Checklist bảo mật (secret, SQLi, IDOR, SSRF)
│   └── maintainability-checklist.md# Checklist độ dễ đọc, xử lý lỗi & edge case
├── scripts/
│   └── quick_scan.py               # Script quét tĩnh deterministic (bắt secret, SQLi, bare except, debug print)
└── assets/
    └── review-report-template.md   # Mẫu báo cáo review chuẩn theo mức độ Critical / Major / Minor
```

## 2. Kiểm tra tự động chuẩn S01

Chạy script kiểm tra cấu trúc skill và chạy thử `quick_scan.py` trên file mẫu `sample_pr.py`:

```bash
python validate_skill.py code-review
python code-review/scripts/quick_scan.py sample_pr.py
```

## 3. Minh chứng Agent gọi đúng Skill

Agent tự nhận diện và thực thi đầy đủ luồng của skill `code-review` trên `sample_pr.py` (`SKILL.md` → `scripts/quick_scan.py` → `references/` → `assets/review-report-template.md`):
- Log chạy thực tế đầy đủ: [`evidence/skill-run-log.md`](./evidence/skill-run-log.md)

![Agent invoking code-review skill - part 1](./evidence/skill-triggered-1.jpg)
![Agent invoking code-review skill - part 2](./evidence/skill-triggered-2.jpg)

## 4. Tự kiểm trước khi nộp
- [x] `name: code-review` đúng quy tắc (`a-z`, `0-9`, `-`, 1–64 ký tự) và trùng khớp 100% tên thư mục `code-review/`.
- [x] `description` (426/1.024 ký tự) nêu rõ **làm gì**, **khi nào dùng** và **khi nào KHÔNG dùng**.
- [x] Đầy đủ 3 thư mục bổ trợ `references/`, `scripts/`, `assets/` và giới hạn vòng lặp (≤ 3 vòng review, ≤ 2 lần retry script).

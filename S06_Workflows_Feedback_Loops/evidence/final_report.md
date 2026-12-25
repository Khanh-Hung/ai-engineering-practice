# QA Test Case Report

- **Feature:** Password Reset Link Expiration
- **Validation Status:** `PASS` (verified via `scripts/validate_test_cases.py` in 3 round(s))
- **Total Cases:** 4

| ID | Category | Title | Expected Result |
| :--- | :--- | :--- | :--- |
| TC-01 | `positive` | Reset password with valid registered email | System sends one-time reset link valid for 15 minutes. |
| TC-02 | `negative` | Submit unregistered email shows generic message | Shows generic message 'If the email exists, a reset link has been sent'. |
| TC-03 | `negative` | Reusing already-used reset link fails | Error page shown with button to request a new link. |
| TC-04 | `boundary` | Reset link expired at 15 minutes 1 second | Link rejected; error page offers button to request a new link. |

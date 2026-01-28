# File Tester (Python Desktop App)

A desktop application built with **Python + Tkinter** for locally analyzing files, running safety/content checks, and previewing file contents.

> No uploads. No servers. Everything runs locally.

---

## ✨ Features

- 📂 Browse and analyze any local file
- 🔐 Compute **SHA-256 hash**
- 🧠 Detect whether file is **text or binary**
- 🧪 Run built-in validation checks:
  - File is not empty
  - File size under 5 MB
  - Extension is allowed
  - MIME type looks reasonable
  - Text content length check
  - Forbidden-word detection
- 👁️ Preview file content:
  - Text preview (UTF-8)
  - Hex preview for binary files
- 📋 Copy SHA-256 or full analysis report
- 🌙 Modern **Dark UI** (Tkinter)

---

## 🖥️ Screens & UI Layout

- **Header**: App title and short description
- **Controls**:
  - Browse file
  - Run test
  - Copy SHA-256
  - Copy full report
- **Left Panel**:
  - File metadata
  - Checks table (PASS / FAIL)
- **Right Panel**:
  - File preview (text or hex)
- **Status Bar**:
  - Clear feedback with color indicators

---

## 🧩 Built-in Checks

The application runs internal checks defined in `run_checks()`:

| Check | Description |
|------|------------|
| `non_empty` | File is not empty |
| `size_under_5mb` | File size ≤ 5 MB |
| `extension_allowed` | Extension in whitelist |
| `mime_is_reasonable` | MIME not suspicious |
| `looks_like_text` | UTF-8 decodable |
| `contains_at_least_10_chars` | Text length validation |
| `contains_no_forbidden_word` | Simple content filter |

You can easily customize these rules.

---

## 📁 Allowed Extensions

```text
.txt  .md  .csv  .json  .py

"""The text of a Xoppi release on GitHub (.github/workflows/xoppi-phat-hanh.yml prints it into a file).

    python tools/xoppi_notes.py <version> <XoppiSetup.exe>

What changed comes from XOPPI-CHANGELOG.md, the same text the app shows on its Update page, then how to install and
the SHA-256 of the file.
"""
from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def changes(version: str, log: str) -> str:
    """The body of `## [version]` in the changelog, or ""."""
    m = re.search(rf"^## \[{re.escape(version)}\][^\n]*\n(.*?)(?=^## \[|\Z)", log.replace("\r\n", "\n"), re.M | re.S)
    return m.group(1).strip() if m else ""


def notes(version: str, exe: Path, log: str) -> str:
    what = changes(version, log)
    if not what:
        raise SystemExit(f"XOPPI-CHANGELOG.md chưa có mục cho bản {version}")
    sha = hashlib.sha256(Path(exe).read_bytes()).hexdigest()
    return f"""Xoppi {version} cho Windows, bản cá nhân miễn phí. Sản phẩm của Tamratdoi studio, xây trên Javis OS (giấy phép MIT).

{what}

### Cài đặt
- **Đang dùng Xoppi:** bấm Cập nhật trong app, không cần tải lại.
- **Cài mới:** tải `XoppiSetup.exe` bên dưới rồi mở. Bộ cài tự tải những gì máy còn thiếu (Git, Python, Node.js, Visual C++) từ nguồn chính thức của từng hãng.
- File cài chưa được ký số, nên Windows có thể hiện cảnh báo "Windows protected your PC". Bấm **More info** rồi **Run anyway** để cài tiếp.

SHA-256 của `XoppiSetup.exe`: `{sha}`
"""


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print(notes(sys.argv[1], Path(sys.argv[2]), (ROOT / "XOPPI-CHANGELOG.md").read_text(encoding="utf-8")), end="")

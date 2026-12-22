"""Publish one Xoppi version to the public release repository (XOPPI.md, "Kho phát hành").

    python tools/xoppi_release.py <clone of the release repository>

Takes the files of HEAD of this source repository (git archive: only committed files, never .env, brains, keys or
state), leaves out what users do not need or should not see, and commits them in the release clone as ONE commit
named after the version: "Xoppi 1.1.0 (Javis OS 0.786.0)". The release history is one commit per version, so the
in-app updater of an install only ever fast-forwards. Pushing is left to the person running it.

Left out: .github/ (no workflows run in the public repository), tests/, XOPPI.md (internal notes).
"""
from __future__ import annotations

import io
import re
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LEAVE_OUT = (".github/", "tests/", "XOPPI.md")
# A file holding something shaped like a real key is refused: a key must never reach the public copy. Shapes, not
# prefixes, so the app's own key detectors and placeholders ("sk-or-v1-…") pass.
SECRET_RE = re.compile(rb"ghp_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{50,}|sk-or-v1-[a-f0-9]{40,}"
                       rb"|sk-ant-api\d\d-[A-Za-z0-9_-]{40,}|AIza[0-9A-Za-z_-]{35}|xox[bp]-[0-9A-Za-z-]{20,}"
                       rb"|-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")


def _git(args, cwd) -> str:
    return subprocess.run(["git", *args], cwd=str(cwd), check=True, capture_output=True, text=True).stdout


def main(dest: str) -> int:
    dst = Path(dest).resolve()
    if not (dst / ".git").exists():
        print(f"{dst} is not a git clone of the release repository", file=sys.stderr)
        return 2
    sys.path.insert(0, str(ROOT / "server"))
    import xoppi
    version = xoppi.version_on_disk(ROOT)
    base = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
    data = subprocess.run(["git", "archive", "--format=tar", "HEAD"], cwd=str(ROOT), check=True,
                          capture_output=True).stdout
    for p in dst.iterdir():                       # the new version replaces the old one entirely
        if p.name == ".git":
            continue
        shutil.rmtree(p) if p.is_dir() and not p.is_symlink() else p.unlink()
    kept = 0
    with tarfile.open(fileobj=io.BytesIO(data)) as tar:
        for m in tar.getmembers():
            name = m.name
            if any(name == x.rstrip("/") or name.startswith(x) for x in LEAVE_OUT):
                continue
            if m.isfile():
                body = tar.extractfile(m).read()
                if SECRET_RE.search(body):
                    print(f"refused: {name} holds something shaped like a key; nothing was committed", file=sys.stderr)
                    return 3
            tar.extract(m, dst, filter="data")
            kept += m.isfile()
    _git(["add", "-A"], dst)
    if not _git(["status", "--porcelain"], dst).strip():
        print(f"nothing changed for Xoppi {version}")
        return 0
    _git(["-c", "user.name=Tamratdoi studio", "-c", "user.email=noreply@users.noreply.github.com",
          "commit", "-q", "-m", f"Xoppi {version} (Javis OS {base})"], dst)
    print(f"Xoppi {version} (Javis OS {base}): {kept} files committed in {dst}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else ""))

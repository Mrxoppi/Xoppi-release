"""Publish one Xoppi version to the public release repository (XOPPI.md, "Kho phát hành").

    python tools/xoppi_release.py <clone of the release repository>

Takes the files of HEAD of this source repository (git archive: only committed files, never .env, brains, keys or
state), leaves out what users do not need or should not see, and commits them in the release clone as ONE commit
named after the version: "Xoppi 1.1.0 (Javis OS 0.786.0)". The release history is one commit per version, so the
in-app updater of an install only ever fast-forwards. Pushing is left to the person running it, and pushing a new version
to main IS publishing it: xoppi-phat-hanh.yml then builds, tries and posts the installer by itself. Push only a version
the owner has said yes to.

Left out: .github/ (none of Javis OS's workflows run in the public repository; the one file kept is the release
workflow, xoppi-phat-hanh.yml), tests/, XOPPI.md (internal notes).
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
KEEP = (".github/workflows/xoppi-phat-hanh.yml",)      # the only workflow the public repository ever has
# A file holding something shaped like a real key is refused: a key must never reach the public copy. Shapes, not
# prefixes, so the app's own key detectors and placeholders ("sk-or-v1-…") pass.
SECRET_RE = re.compile(rb"ghp_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{50,}|sk-or-v1-[a-f0-9]{40,}"
                       rb"|sk-ant-api\d\d-[A-Za-z0-9_-]{40,}|AIza[0-9A-Za-z_-]{35}|xox[bp]-[0-9A-Za-z-]{20,}"
                       rb"|-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")


# Installs of Xoppi 1.1.0 read server/xoppi.py of the release with the PC's ANSI code page (fixed in 1.1.1). A letter
# that page cannot decode would hide this release, and every later one, from them for good.
OLD_READER_CODEPAGES = ("cp1252", "cp1258", "cp1250", "cp1251", "cp932", "cp949", "cp950")


def unreadable_for_old_installs(raw: bytes) -> str:
    """"" when every code page above decodes server/xoppi.py, else what to fix."""
    for cp in OLD_READER_CODEPAGES:
        try:
            raw.decode(cp)
        except UnicodeDecodeError as e:
            line = raw[:e.start].count(b"\n") + 1
            return f"server/xoppi.py line {line} has a letter {cp} cannot read; write that sentence without it"
    return ""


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
    with tarfile.open(fileobj=io.BytesIO(data)) as tar:
        names = set(tar.getnames())
        bad = unreadable_for_old_installs(tar.extractfile("server/xoppi.py").read())
        log = tar.extractfile(xoppi.CHANGELOG).read().decode("utf-8") if xoppi.CHANGELOG in names else ""
    if not bad and f"## [{version}]" not in log:
        bad = f"{xoppi.CHANGELOG} has no entry for {version}"
    if bad:
        print(f"refused: {bad}; nothing was committed", file=sys.stderr)
        return 4
    for p in dst.iterdir():                       # the new version replaces the old one entirely
        if p.name == ".git":
            continue
        shutil.rmtree(p) if p.is_dir() and not p.is_symlink() else p.unlink()
    kept = 0
    with tarfile.open(fileobj=io.BytesIO(data)) as tar:
        for m in tar.getmembers():
            name = m.name
            if name not in KEEP and any(name == x.rstrip("/") or name.startswith(x) for x in LEAVE_OUT):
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
    print("Pushing it to main publishes this version: updates reach users at once, and the installer is built and posted.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else ""))

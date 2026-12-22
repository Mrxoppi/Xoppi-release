"""Xoppi: the Tamratdoi studio edition of Javis OS (MIT), kept in one file so upstream merges stay easy.

Xoppi follows Javis OS (https://github.com/blogminhquy/javis-os, MIT, (c) Nguyen Minh Quy) and merges its releases,
so everything that makes this copy Xoppi lives here, behind environment variables, instead of being spread through
the code. A file of Javis OS changes only where it must ask this module (see XOPPI.md, "What differs from Javis OS").

What this module decides, at import, for this process and every process it starts:

- No install count is sent to Javis OS: JAVIS_INSTALL_PING_URL defaults to "" (install_ping.py then sends nothing
  and writes no file). Set XOPPI_INSTALL_PING_URL to a counter of Tamratdoi studio to turn one on.
- No release check against Javis OS: JAVIS_RELEASE_FEED_URL defaults to XOPPI_RELEASE_RAW, which is "" until
  Xoppi has a public release source (release_feed.py then asks nobody).
- The Update button merges XOPPI_RELEASE_GIT / XOPPI_RELEASE_BRANCH (updater.release_source), "" by default:
  the updater then stops with a clear message instead of pulling Javis OS over Xoppi.
- The default display name is Xoppi (WORKSPACE_NAME) and the default port 7790 (JAVIS_PORT), for an install that has
  not set them. The Windows scripts (start/stop/setup/watchdog) use 7790 too, and stop only this folder's server.

A value the owner already set in the environment or .env always wins: only unset variables get these defaults.
"""
import os
import re
import subprocess
import threading
import time
from pathlib import Path

PRODUCT = "Xoppi"
PUBLISHER = "Tamratdoi studio"
CREDIT = "Xoppi · sản phẩm của Tamratdoi studio"   # shown in the dashboard footer
# Who the assistant is, in the owner's main prompt. Javis OS's own instructions still say "Javis" in many places, and
# folders, files and tools keep that name (the brain's Javis/ folder, javis-cli...), so this says how to read them.
IDENTITY = ("Your name is Xoppi, a personal assistant made by Tamratdoi studio. Introduce yourself as Xoppi, never as "
            "Javis. Wherever these instructions say Javis or Javis OS, they mean you and this system, Xoppi; folder, "
            "file, command and tool names that contain \"javis\" keep that spelling.")
DEFAULT_PORT = "7790"   # Javis OS uses 7777; a different port lets both run on one machine
UPSTREAM = "https://github.com/blogminhquy/javis-os"   # where Xoppi merges releases from (by hand, see XOPPI.md)


def _env(name: str, default: str = "") -> str:
    return str(os.environ.get(name, default) or "").strip()


# Where the Update button merges from. Installs come from the public release repository (one clean commit per Xoppi
# version, no sign-in needed). A copy cloned from Xoppi's private source repository (the owner's own machines) keeps
# following that one, read from its own `origin`, because the two histories are unrelated and cannot be merged.
# XOPPI_RELEASE_GIT overrides both; set to "" it turns the check and the merge off.
PUBLIC_RELEASE_GIT = "https://github.com/Mrxoppi/xoppi-release.git"
SOURCE_GIT = "https://github.com/Mrxoppi/Xoppi.git"


def _default_release_git() -> str:
    try:
        r = subprocess.run(["git", "remote", "get-url", "origin"], cwd=str(Path(__file__).resolve().parent.parent),
                           capture_output=True, text=True, timeout=10)
        url = (r.stdout or "").strip().rstrip("/")
        if url.lower().removesuffix(".git").endswith("github.com/mrxoppi/xoppi"):
            return SOURCE_GIT
    except Exception:  # noqa: BLE001 - no git: the public repository
        pass
    return PUBLIC_RELEASE_GIT


RELEASE_GIT = _env("XOPPI_RELEASE_GIT", "\0")
if RELEASE_GIT == "\0":
    RELEASE_GIT = _default_release_git()
RELEASE_BRANCH = _env("XOPPI_RELEASE_BRANCH", "main") or "main"
RELEASE_RAW = _env("XOPPI_RELEASE_RAW").rstrip("/")       # raw file base of that branch, for VERSION and CHANGELOG
INSTALL_PING_URL = _env("XOPPI_INSTALL_PING_URL")


def apply_defaults() -> None:
    """Point the Javis OS switches at Xoppi's sources. Only fills variables that are not set."""
    os.environ.setdefault("JAVIS_INSTALL_PING_URL", INSTALL_PING_URL)
    os.environ.setdefault("JAVIS_RELEASE_FEED_URL", RELEASE_RAW)
    os.environ.setdefault("WORKSPACE_NAME", PRODUCT)
    os.environ.setdefault("JAVIS_PORT", DEFAULT_PORT)


def release_source():
    """(remote, branch) the in-app updater merges; remote is "" while Xoppi has no release source."""
    return RELEASE_GIT, RELEASE_BRANCH


# Xoppi's own version, shown in the app (sidebar, Settings). VERSION in the repo root stays Javis OS's number
# (0.785.0 at the start) because the updater, the release notes and every merge from Javis OS read it; XOPPI.md
# keeps the pairing. Raise this by hand with each Xoppi release.
VERSION = "1.1.0"

# Product name in texts the app shows that do not go through the dictionaries (dashboard/i18n/index.js does those):
# hard-coded labels in dashboard scripts and the connector catalog. Scripts get the two-word names and the quoted
# word "Javis" only, so code (JavisI18n, javis-cli) is never touched; catalog text, which is display only, also gets a bare "Javis".
_SCRIPT_SWAPS = ((b"Javis Store", b"Xoppi Store"), (b"Javis Core", b"Xoppi Core"), (b"JAVIS OS", b"XOPPI"),
                 (b"Javis OS", b"Xoppi"), (b'"Javis"', b'"Xoppi"'))


def brand_script(rel: str, raw: bytes) -> bytes:
    """A dashboard .js file as served: Javis OS's product names in its labels read Xoppi."""
    if not str(rel).endswith(".js"):
        return raw
    for old, new in _SCRIPT_SWAPS:
        raw = raw.replace(old, new)
    return raw


def brand_text(s):
    """Display text: Javis OS / JAVIS OS / Javis -> Xoppi; lowercase names (javis-zalo, .javis) are left alone."""
    if not isinstance(s, str):
        return s
    return re.sub(r"\bJavis\b", PRODUCT, s.replace("Javis OS", PRODUCT).replace("JAVIS OS", PRODUCT.upper()))


def brand_obj(obj):
    """brand_text on every string inside lists and dicts (values only, never keys)."""
    if isinstance(obj, str):
        return brand_text(obj)
    if isinstance(obj, list):
        return [brand_obj(v) for v in obj]
    if isinstance(obj, dict):
        return {k: brand_obj(v) for k, v in obj.items()}
    return obj


# System skills Javis OS seeds into every brain that Xoppi leaves out (owner's choice, 22/12: a leaner vault). Their
# files stay in .claude/skills so merges from Javis OS stay clean; system_sync skips them, and removes the copies it
# seeded earlier into a brain while they are unchanged. javis-builder stays: the app loads it to build agents and loops.
DROPPED_SYSTEM_SKILLS = ("security-audit", "html-to-webcake")


# ---- Release check against Xoppi's repository (git, not a raw-file URL: the repository is private) ----
# A raw file of a private GitHub repository needs a token, so the check asks git, which uses the sign-in this machine
# already has: `git fetch` of the release branch into its own ref (refs/xoppi/release, never origin or FETCH_HEAD),
# then VERSION is read from that commit's server/xoppi.py. git never prompts here (GIT_TERMINAL_PROMPT=0,
# GCM_INTERACTIVE=never): a machine with no sign-in only gets "no check". At most once in six hours, in a thread, so
# the dashboard never waits for the network.
# Used while there is no raw-file base (XOPPI_RELEASE_RAW): a public repository can set one and use the usual feed.
GIT_FEED = bool(RELEASE_GIT) and not RELEASE_RAW
FEED_REF = "refs/xoppi/release"
FEED_TTL = 6 * 3600
_feed = {"ts": 0.0, "version": "", "error": "", "busy": False}
_feed_lock = threading.Lock()
_VER_RE = re.compile(r'^VERSION\s*=\s*"([0-9]+(?:\.[0-9]+){1,3})"', re.M)
ROOT = Path(__file__).resolve().parent.parent


def version_in(text: str) -> str:
    """VERSION = "x.y.z" of an xoppi.py text, or ""."""
    m = _VER_RE.search(text or "")
    return m.group(1) if m else ""


def version_on_disk(root=None) -> str:
    """Xoppi's version in the code on disk now (the updater reads it after a merge, before its own import is new)."""
    try:
        return version_in((Path(root or ROOT) / "server" / "xoppi.py").read_text(encoding="utf-8")) or VERSION
    except OSError:
        return VERSION


def _git_env() -> dict:
    return dict(os.environ, GIT_TERMINAL_PROMPT="0", GCM_INTERACTIVE="never", GIT_ASKPASS="echo")


def _refresh_feed(root) -> None:
    ver, err = "", ""
    try:
        r = subprocess.run(["git", "fetch", "--quiet", "--no-tags", RELEASE_GIT,
                            f"+refs/heads/{RELEASE_BRANCH}:{FEED_REF}"],
                           cwd=str(root), env=_git_env(), capture_output=True, text=True, timeout=90)
        if r.returncode != 0:
            err = (r.stderr or r.stdout or "git fetch failed").strip().splitlines()[-1][:200]
        else:
            s = subprocess.run(["git", "show", f"{FEED_REF}:server/xoppi.py"], cwd=str(root), env=_git_env(),
                               capture_output=True, text=True, timeout=30)
            ver = version_in(s.stdout) if s.returncode == 0 else ""
            err = "" if ver else "no VERSION in the release branch"
    except Exception as e:  # noqa: BLE001 - no git, timeout: no check this time
        err = f"{type(e).__name__}: {e}"[:200]
    with _feed_lock:
        _feed.update(ts=time.time(), version=ver, error=err, busy=False)


def latest_release(root=None, wait: bool = False):
    """(newest Xoppi version on the release branch, error). Answers from the last check and starts a new one in the
    background when that is older than FEED_TTL; wait=True checks now (the Update button, about to merge)."""
    if not RELEASE_GIT:
        return "", "no release source"
    root = root or ROOT
    with _feed_lock:
        stale = time.time() - _feed["ts"] > FEED_TTL
        start = (stale or wait) and not _feed["busy"]
        if start:
            _feed["busy"] = True
    if start:
        if wait:
            _refresh_feed(root)
        else:
            threading.Thread(target=_refresh_feed, args=(root,), daemon=True, name="xoppi-feed").start()
    with _feed_lock:
        return _feed["version"], _feed["error"]


# Javis OS 0.786.0 added a locked "Staff" menu item that advertises Javis Business. Xoppi sells its own Team package
# later (XOPPI.md, round 4), so no locked item is shown until then (main.py, GET /ui/plugin-menu).
HIDE_LOCKED_SLOTS = True

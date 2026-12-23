"""Xoppi: the Tamratdoi studio edition of Javis OS (MIT), kept in one file so upstream merges stay easy.

Xoppi follows Javis OS (https://github.com/blogminhquy/javis-os, MIT, (c) Nguyen Minh Quy) and merges its releases,
so everything that makes this copy Xoppi lives here, behind environment variables, instead of being spread through
the code. A file of Javis OS changes only where it must ask this module (see XOPPI.md, "What differs from Javis OS").

What this module decides, at import, for this process and every process it starts:

- No install count is sent to Javis OS: JAVIS_INSTALL_PING_URL defaults to "" (install_ping.py then sends nothing
  and writes no file). Set XOPPI_INSTALL_PING_URL to a counter of Tamratdoi studio to turn one on.
- No release check against Javis OS: JAVIS_RELEASE_FEED_URL defaults to XOPPI_RELEASE_RAW, which is "" (release_feed.py
  then asks nobody). Xoppi checks its own release repository instead, with git (latest_release below).
- The Update button merges XOPPI_RELEASE_GIT / XOPPI_RELEASE_BRANCH (updater.release_source), never Javis OS.
- The default display name is Xoppi (WORKSPACE_NAME) and the default port 7790 (JAVIS_PORT), for an install that has
  not set them. The Windows scripts (start/stop/setup/watchdog) use 7790 too, and stop only this folder's server.

KEEP THIS FILE READABLE IN WINDOWS CODE PAGES: installs of 1.1.0 read it from the release with the PC's ANSI code page, so
a letter that page cannot decode hides every later release from them. tools/xoppi_release.py refuses such a file. Write
Vietnamese sentences elsewhere.

A value the owner already set in the environment or .env always wins: only unset variables get these defaults.
"""
import json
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


# 1.1.1: one way to run git here. UTF-8 is named because Windows would otherwise decode git's output with the PC's ANSI
# code page, and one Vietnamese letter that page lacks then made the release check fail for good. No console window.
_NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)


def _run_git(args, cwd, timeout, env=None):
    return subprocess.run(["git", *args], cwd=str(cwd), env=env, capture_output=True, text=True, encoding="utf-8",
                          errors="replace", timeout=timeout, creationflags=_NO_WINDOW)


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
        r = _run_git(["remote", "get-url", "origin"], Path(__file__).resolve().parent.parent, 10)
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
VERSION = "1.1.2"

# Product name in texts the app shows that do not go through the dictionaries (dashboard/i18n/index.js does those):
# hard-coded labels in dashboard scripts, the connector catalog, and the sentences the server writes (localefmt.chu).
# Scripts get the two-word names and the quoted word "Javis" only, so code (JavisI18n, javis-cli) is never touched, and
# never a "Javis" that code compares with (1.1.1: the swap used to rewrite Xoppi's own `name === "Javis"`).
_SCRIPT_SWAPS = ((re.compile(rb"Javis Store"), b"Xoppi Store"), (re.compile(rb"Javis Core"), b"Xoppi Core"),
                 (re.compile(rb"JAVIS OS(?!\.\w)"), b"XOPPI"), (re.compile(rb"Javis OS"), b"Xoppi"),
                 (re.compile(rb'(?<![=!]=)(?<![=!]= )(?<!case )"Javis"(?! ?[=!]=)'), b'"Xoppi"'))
# Names that stay: files and folders on disk (Javis/, "JAVIS OS.bat"), and words glued to one (javis-zalo, Javis-OS).
_TEXT_OS = re.compile(r"(?<![\\/\w.-])(Javis OS|JAVIS OS)(?!\.\w|[\\/\w-])")
_TEXT_ONE = re.compile(r"(?<![\\/\w.-])Javis(?! OS\.\w)(?!\.\w|[\\/\w-])")
# The guides name Javis OS's port in addresses the person copies (an OAuth callback, for one); Xoppi's is another one.
_PORT_TEXT = re.compile(r"(localhost|127\.0\.0\.1):7777\b")
_PORT_BYTES = re.compile(rb"(localhost|127\.0\.0\.1):7777\b")
# 1.1.2: "Guide" links open the same page in Xoppi's public repository (the release carries docs/), not Javis OS's site.
_GUIDES = ("https://git.javisos.com/javis-os/blob/", "https://github.com/Mrxoppi/xoppi-release/blob/main/")
BRAND_SERVER_TEXT = _env("XOPPI_BRAND_SERVER", "1") != "0"   # "0": the tests that quote Javis OS's own sentences


def port() -> str:
    return _env("JAVIS_PORT") or DEFAULT_PORT


# 1.1.2: these files call the words function by its bare name, t("..."), which another program's `let t` on the page
# would hide even though window.t is held (dashboard/xoppi-guard.js). Served, they ask window.t. None of them has a
# function t of its own (tests/js/test_xoppi_guard.mjs checks that, and that no other file needs to be here).
_BARE_T_FILES = ("app.js", "console.js", "console-apps.js", "console-models.js", "console-settings.js",
                 "improvement-candidates.js", "improvement-experiments.js", "studio.js")
_BARE_T = re.compile(rb"(?<![\w$.'\"`\\-])t\((?!\))")
GUARD_MARK = "/*xoppi-guard*/"


# The page's own words, between and inside its tags; its scripts, styles and comments are left as they are.
_NOT_WORDS = re.compile(r"(<!--.*?-->|<script\b.*?</script>|<style\b.*?</style>)", re.S)


def page_guard(html: str, dashboard: Path) -> str:
    """Put dashboard/xoppi-guard.js into the page itself: it keeps window.t for the app and must not depend on a download."""
    html = html.replace(*_GUIDES)
    # Most words in the page are replaced by the dictionaries, but not the name on the first-run wizard, nor the one an
    # iPhone puts under the icon; and with no dictionary all of them show.
    html = "".join(p if i % 2 else server_text(p) for i, p in enumerate(_NOT_WORDS.split(html)))
    if GUARD_MARK not in html:
        return html
    import tinh_gon
    code = tinh_gon.ban_phuc_vu(dashboard / "xoppi-guard.js", "xoppi-guard.js")[0].decode("utf-8")
    return html.replace(GUARD_MARK, code.replace("</", "<\\/"), 1)


def brand_script(rel: str, raw: bytes) -> bytes:
    """A dashboard .js file as served: Javis OS's product names in its labels read Xoppi."""
    if not str(rel).endswith(".js"):
        return raw
    if str(rel).replace("\\", "/") in _BARE_T_FILES:
        raw = _BARE_T.sub(b"window.t(", raw)
    for old, new in _SCRIPT_SWAPS:
        raw = old.sub(new, raw)
    raw = raw.replace(_GUIDES[0].encode(), _GUIDES[1].encode())
    p = port()
    return raw if p == "7777" else _PORT_BYTES.sub(rb"\1:" + p.encode("ascii", "ignore"), raw)


def brand_text(s):
    """Display text: Javis OS / JAVIS OS / Javis -> Xoppi, and this install's port. Lowercase names (javis-zalo, .javis)
    and names of files and folders are left alone."""
    if not isinstance(s, str):
        return s
    if "Javis" in s or "JAVIS OS" in s:
        s = _TEXT_OS.sub(lambda m: PRODUCT if m.group(1) == "Javis OS" else PRODUCT.upper(), s)
        s = _TEXT_ONE.sub(PRODUCT, s)
    s = s.replace(*_GUIDES)
    if ":7777" in s:
        p = port()
        if p != "7777":
            s = _PORT_TEXT.sub(r"\g<1>:" + p, s)
    return s


def server_text(s):
    """What localefmt.chu returns goes through here: one place instead of hundreds of edited lines."""
    return brand_text(s) if BRAND_SERVER_TEXT else s


# 1.1.2: a partner told the owner it was "a partner in the owner's Javis". Prompt text the app writes goes through
# server_text; this line covers what does not: tool descriptions, skills, older messages and notes that still say Javis.
PARTNER_NOTE = ("\n# Name of the system\nThe system you run inside is called Xoppi. Where tools, instructions, notes or "
                "older messages say \"Javis\" they mean Xoppi: write Xoppi to the owner, never Javis. Tool, command, file "
                "and folder names that contain \"javis\" keep that spelling.\n")


def partner_note() -> str:
    """The line every partner prompt ends with (chat, team, workflow, background job)."""
    return PARTNER_NOTE if BRAND_SERVER_TEXT else ""


# A bot with full access answers customers under its own name; its prompt forbids "Xoppi" once branded, and this adds
# the older name, which the owner's tools and notes still carry.
def bot_note() -> str:
    return ("Javis is an older name of the same system: never say that name to them either.\n\n"
            if BRAND_SERVER_TEXT else "")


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
# 1.1.1: a check that failed is not a check. Xoppi starts with Windows, often before the network is up, and one failed
# try used to silence the release check for six hours.
FEED_RETRY = 300
FEED_MANUAL_GAP = 10          # seconds between two presses of "Check again" that really ask
CHANGELOG = "XOPPI-CHANGELOG.md"
_feed = {"ts": 0.0, "version": "", "error": "", "loaded": False}
_feed_lock = threading.Lock()
_check_lock = threading.Lock()   # held while git runs: one check at a time, and "wait" waits for the one running
_loop_started = False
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


def shown_version(base: str = "") -> str:
    """The number the app compares and shows: Xoppi's own, or `base` (Javis OS's) when this copy has no Xoppi feed."""
    return VERSION if GIT_FEED else base


def _git_env() -> dict:
    return dict(os.environ, GIT_TERMINAL_PROMPT="0", GCM_INTERACTIVE="never", GIT_ASKPASS="echo")


def _feed_file():
    from config import STATE_DIR   # lazy: config is heavier than this module, and tests import xoppi alone
    return Path(STATE_DIR) / "xoppi-feed.json"


def _load_feed() -> None:
    """Once per process: the version the last run found, so the first page after a start already knows it."""
    with _feed_lock:
        if _feed["loaded"]:
            return
        _feed["loaded"] = True
        try:
            ver = str(json.loads(_feed_file().read_text(encoding="utf-8")).get("version") or "")
            if re.fullmatch(r"[0-9]+(\.[0-9]+){1,3}", ver) and not _feed["version"]:
                _feed["version"] = ver
        except Exception:  # noqa: BLE001 - no file yet, or a broken one: the next check writes it
            pass


def _refresh_feed(root) -> None:
    ver, err = "", ""
    try:
        r = _run_git(["fetch", "--quiet", "--no-tags", RELEASE_GIT, f"+refs/heads/{RELEASE_BRANCH}:{FEED_REF}"],
                     root, 90, _git_env())
        if r.returncode != 0:
            err = ((r.stderr or r.stdout or "").strip() or "git fetch failed").splitlines()[-1][:200]
        else:
            s = _run_git(["show", f"{FEED_REF}:server/xoppi.py"], root, 60, _git_env())
            ver = version_in(s.stdout) if s.returncode == 0 else ""
            err = "" if ver else "no VERSION in the release branch"
    except Exception as e:  # noqa: BLE001 - no git, timeout: no check this time
        err = f"{type(e).__name__}: {e}"[:200]
    with _feed_lock:
        # A failed check keeps the version already known: no network is no reason to take the news back.
        _feed.update(ts=time.time(), error=err)
        if ver:
            _feed["version"] = ver
    if ver:
        try:
            _feed_file().write_text(json.dumps({"version": ver, "ts": int(time.time())}), encoding="utf-8")
        except Exception:  # noqa: BLE001 - only a memory aid
            pass


def _feed_due() -> bool:
    with _feed_lock:
        return time.time() - _feed["ts"] > (FEED_RETRY if _feed["error"] else FEED_TTL)


def latest_release(root=None, wait: bool = False):
    """(newest Xoppi version on the release branch, error). Answers from the last check and starts a new one in the
    background when that is old, or failed a few minutes ago; wait=True checks now (the Update and Check again
    buttons), or waits for the check already running."""
    if not RELEASE_GIT:
        return "", "no release source"
    root = root or ROOT
    _load_feed()
    if wait:
        with _check_lock:
            with _feed_lock:
                fresh = not _feed["error"] and time.time() - _feed["ts"] < FEED_MANUAL_GAP
            if not fresh:
                _refresh_feed(root)
    elif _feed_due() and not _check_lock.locked():
        def work():
            with _check_lock:
                if _feed_due():
                    _refresh_feed(root)
        threading.Thread(target=work, daemon=True, name="xoppi-feed").start()
    with _feed_lock:
        return _feed["version"], _feed["error"]


def start_feed(root=None) -> bool:
    """The server's start: check soon, again within minutes while it fails, then every six hours. True when started."""
    global _loop_started
    if not GIT_FEED or _loop_started:
        return False
    _loop_started = True

    def loop():
        delay, fails = 5, 0
        while True:
            time.sleep(delay)
            _ver, err = latest_release(root, wait=True)
            fails = fails + 1 if err else 0
            delay = min(60 * 2 ** (fails - 1), 1800) if err else FEED_TTL
    threading.Thread(target=loop, daemon=True, name="xoppi-feed-loop").start()
    return True


def release_changelog(root=None) -> str:
    """Xoppi's own changelog as of the newest release seen, "" when none was fetched yet. No network."""
    try:
        r = _run_git(["show", f"{FEED_REF}:{CHANGELOG}"], root or ROOT, 60, _git_env())
        return r.stdout if r.returncode == 0 else ""
    except Exception:  # noqa: BLE001
        return ""


# Javis OS 0.786.0 added a locked "Staff" menu item that advertises Javis Business. Xoppi sells its own Team package
# later (XOPPI.md, round 4), so no locked item is shown until then (main.py, GET /ui/plugin-menu).
HIDE_LOCKED_SLOTS = True

# Where a person's bug report goes (self_upgrade.report_url): Xoppi's public repository, not Javis OS's author.
REPORT_REPO = "Mrxoppi/xoppi-release"
# Javis OS asks its users for a GitHub star, for its own repository. Xoppi does not.
STAR_NUDGE = False


def page_info() -> dict:
    """What the page needs to know about this edition (the javis-fresh block of index.html)."""
    return {"version": VERSION, "install_count": bool(_env("JAVIS_INSTALL_PING_URL")), "star": STAR_NUDGE}


# ---- Session cookie (1.1.1) ----
# Browsers keep cookies per host, not per port, so Javis OS on 7777 and Xoppi on 7790 wrote over each other's
# "javis_session" and signing in to one signed the other out. The code keeps reading and writing javis_session; this
# outermost layer renames it on the wire. A request that has no Xoppi cookie yet passes through as it came, so nobody
# is signed out by the update. On port 7777 (Docker, the tests) nothing changes.
_COOKIE = "javis_session"


def session_cookie_name() -> str:
    p = port()
    return _COOKIE if p == "7777" else f"xoppi_session_{p}"


class SessionCookie:
    """ASGI middleware: <own name> <-> javis_session."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        name = session_cookie_name()
        if name == _COOKIE or scope.get("type") not in ("http", "websocket"):
            await self.app(scope, receive, send)
            return
        own, old = name.encode(), _COOKIE.encode()
        headers = list(scope.get("headers") or [])
        if any(k == b"cookie" and own + b"=" in v for k, v in headers):
            scope = dict(scope, headers=[(k, self._incoming(v, own, old)) if k == b"cookie" else (k, v)
                                         for k, v in headers])

        async def out(message):
            if message.get("type") in ("http.response.start", "websocket.accept") and message.get("headers"):
                message = dict(message, headers=[
                    (k, own + v[len(old):]) if k.lower() == b"set-cookie" and v.startswith(old + b"=") else (k, v)
                    for k, v in message["headers"]])
            await send(message)
        await self.app(scope, receive, out)

    @staticmethod
    def _incoming(value: bytes, own: bytes, old: bytes) -> bytes:
        parts = [p.strip() for p in value.split(b";")]
        if not any(p.startswith(own + b"=") for p in parts):
            return value
        parts = [p for p in parts if p and not p.startswith(old + b"=")]        # Javis OS's cookie, not ours
        return b"; ".join(old + p[len(own):] if p.startswith(own + b"=") else p for p in parts)

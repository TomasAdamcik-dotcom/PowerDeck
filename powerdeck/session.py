"""Install and go: what the app sets up in the user's session when it starts.

The packages enable the guard for every graphical session and start the top-bar icon at login,
but right after installing nothing runs until the next login. Opening PowerDeck from the app menu
starts the guard (unless the user masked it), and the window says how to get the top-bar icon
when GNOME has no AppIndicator extension. Only user-side commands, no root.
"""
from __future__ import annotations

from pathlib import Path

from .runner import Runner

GUARD_UNIT = "powerdeck-guard.service"
RUNNING, STARTED, MASKED, MISSING, FAILED = "running", "started", "masked", "missing", "failed"

# Ubuntu ships its own copy (enabled by default); Debian, Fedora and Arch package the upstream one
APPINDICATOR_UUIDS = ("ubuntu-appindicators@ubuntu.com", "appindicatorsupport@rgcjonas.gmail.com")
APPINDICATOR_PACKAGE = "gnome-shell-extension-appindicator"  # same name on Debian, Fedora, Arch


def extension_dirs() -> list[Path]:
    return [Path("/usr/share/gnome-shell/extensions"), Path.home() / ".local/share/gnome-shell/extensions"]


def ensure_guard(run: Runner) -> str:
    """Start the guard if it is installed, not running and not masked by the user."""
    rc, state = run(["systemctl", "--user", "is-active", GUARD_UNIT])
    if state.strip() in ("active", "activating", "reloading"):
        return RUNNING
    rc, state = run(["systemctl", "--user", "is-enabled", GUARD_UNIT])
    state = state.strip()
    if state.startswith("masked"):
        return MASKED
    if rc != 0 and state not in ("disabled", "indirect"):  # not installed (source tree) or unknown
        return MISSING
    rc, _out = run(["systemctl", "--user", "start", GUARD_UNIT])
    return STARTED if rc == 0 else FAILED


def appindicator_extension(dirs: list[Path] | None = None) -> str | None:
    """UUID of an installed AppIndicator extension, or None."""
    for uuid in APPINDICATOR_UUIDS:
        if any((d / uuid).is_dir() for d in (dirs if dirs is not None else extension_dirs())):
            return uuid
    return None


def enable_extension(uuid: str) -> list[str]:
    return ["gnome-extensions", "enable", uuid]

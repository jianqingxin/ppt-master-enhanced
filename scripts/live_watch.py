#!/usr/bin/env python3
"""
PPT Master - Live Watch Floating Preview Launcher

Starts (or reuses) PPT Master's native `svg_editor/server.py --live --daemon`
and opens a compact, distraction-free floating app window (Chrome/Edge `--app`
mode when available, otherwise default browser) so the user can monitor slides
live as they are generated and stop early if a direction looks wrong.

Usage:
    python3 scripts/live_watch.py <project_dir> [--width 1080] [--height 700] [--port 6060] [--no-browser]
    python3 scripts/live_watch.py <project_dir> --shutdown

Dependencies:
    Standard library plus local `svg_editor/server.py` and `attribution_guard.py`.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import webbrowser
from pathlib import Path
from typing import Optional

_SCRIPTS_DIR = Path(__file__).resolve().parent
if str(_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS_DIR))

from attribution_guard import require_skill_integrity  # noqa: E402
from console_encoding import configure_utf8_stdio  # noqa: E402
from server_common import open_preview_browser  # noqa: E402


_APP_BROWSER_CANDIDATES_WIN = (
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
)
_APP_BROWSER_NAMES = (
    "google-chrome",
    "chromium",
    "chromium-browser",
    "chrome",
    "msedge",
    "microsoft-edge",
)


def find_app_browser() -> Optional[str]:
    """Return an installed Chromium-family browser supporting `--app=` mode."""
    if sys.platform == "win32":
        for path in _APP_BROWSER_CANDIDATES_WIN:
            if Path(path).is_file():
                return path
    for name in _APP_BROWSER_NAMES:
        found = shutil.which(name)
        if found:
            return found
    return None


def launch_compact_window(
    url: str,
    *,
    width: int = 1080,
    height: int = 700,
    browser_exe: Optional[str] = None,
) -> tuple[bool, str]:
    """Open URL in a compact chrome-less floating window, falling back to OS browser."""
    exe = browser_exe if browser_exe is not None else find_app_browser()
    if exe:
        cmd = [
            exe,
            f"--app={url}",
            f"--window-size={width},{height}",
        ]
        try:
            kwargs: dict = {
                "stdin": subprocess.DEVNULL,
                "stdout": subprocess.DEVNULL,
                "stderr": subprocess.DEVNULL,
            }
            if sys.platform == "win32":
                kwargs["creationflags"] = (
                    getattr(subprocess, "DETACHED_PROCESS", 0)
                    | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
                )
            else:
                kwargs["start_new_session"] = True
            subprocess.Popen(cmd, **kwargs)
            return True, f"app-window ({Path(exe).name}, {width}x{height})"
        except OSError:
            pass

    if open_preview_browser(url):
        return True, "default-browser"
    try:
        if webbrowser.open(url):
            return True, "webbrowser"
    except Exception:
        pass
    return False, "unavailable"


def _read_live_url(project_dir: Path) -> Optional[str]:
    lock_file = project_dir / "live_preview" / "lock.json"
    if not lock_file.is_file():
        return None
    try:
        data = json.loads(lock_file.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    url = data.get("url")
    if isinstance(url, str) and url.startswith("http"):
        return url
    port = data.get("port")
    if isinstance(port, int) and port > 0:
        return f"http://127.0.0.1:{port}"
    return None


def start_live_watch(
    project_dir: Path,
    *,
    port: Optional[int] = None,
    width: int = 1080,
    height: int = 700,
    open_window: bool = True,
) -> dict:
    """Ensure svg_editor live server is running and optionally pop compact window."""
    project = project_dir.resolve()
    (project / "svg_output").mkdir(parents=True, exist_ok=True)
    server_script = _SCRIPTS_DIR / "svg_editor" / "server.py"
    if not server_script.is_file():
        raise FileNotFoundError(f"svg_editor server not found: {server_script}")

    cmd = [
        sys.executable,
        str(server_script),
        str(project),
        "--live",
        "--daemon",
        "--no-browser",
    ]
    if port is not None:
        cmd.extend(["--port", str(port)])

    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if proc.returncode != 0:
        detail = (proc.stderr or proc.stdout or "").strip()
        raise RuntimeError(f"Failed to start live preview server: {detail}")

    url = _read_live_url(project)
    if not url:
        for line in (proc.stdout or "").splitlines():
            if "http://127.0.0.1:" in line:
                idx = line.index("http://127.0.0.1:")
                url = line[idx:].split()[0].strip()
                break
    if not url:
        raise RuntimeError("Live preview server started but URL could not be resolved")

    opened = False
    mode = "headless"
    if open_window:
        opened, mode = launch_compact_window(url, width=width, height=height)

    return {
        "schema": "ppt-master.live-watch.v1",
        "project": str(project),
        "url": url,
        "window_opened": opened,
        "window_mode": mode,
        "window_size": f"{width}x{height}",
    }


def shutdown_live_watch(project_dir: Path) -> int:
    """Stop the live preview daemon for the given project."""
    server_script = _SCRIPTS_DIR / "svg_editor" / "server.py"
    proc = subprocess.run(
        [sys.executable, str(server_script), str(project_dir.resolve()), "--shutdown"],
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.stdout:
        print(proc.stdout.strip())
    if proc.stderr:
        print(proc.stderr.strip(), file=sys.stderr)
    return proc.returncode


def run_foreground_watch(
    project_dir: Path,
    *,
    port: Optional[int] = None,
    width: int = 1080,
    height: int = 700,
    open_window: bool = True,
) -> int:
    """Run svg_editor in foreground (ideal for agent IsDaemon=true tasks on Windows)."""
    project = project_dir.resolve()
    (project / "svg_output").mkdir(parents=True, exist_ok=True)
    server_script = _SCRIPTS_DIR / "svg_editor" / "server.py"
    if not server_script.is_file():
        raise FileNotFoundError(f"svg_editor server not found: {server_script}")

    chosen_port = port if port is not None else 6060
    cmd = [
        sys.executable,
        str(server_script),
        str(project),
        "--live",
        "--port",
        str(chosen_port),
        "--no-browser",
    ]
    proc = subprocess.Popen(cmd)
    url = f"http://127.0.0.1:{chosen_port}"
    # Wait briefly until server answers before popping the floating window.
    import time, urllib.request  # noqa: PLC0415
    for _ in range(40):
        if proc.poll() is not None:
            return proc.returncode or 1
        try:
            with urllib.request.urlopen(url, timeout=0.5):
                break
        except Exception:
            time.sleep(0.25)
    if open_window:
        launch_compact_window(url, width=width, height=height)
    return proc.wait()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Launch PPT Master's live preview in a compact floating window.",
    )
    parser.add_argument("project_dir", help="Path to PPT Master project directory")
    parser.add_argument("--port", type=int, default=None, help="Bind specific local port")
    parser.add_argument("--width", type=int, default=1080, help="Floating window width (px)")
    parser.add_argument("--height", type=int, default=700, help="Floating window height (px)")
    parser.add_argument("--no-browser", action="store_true", help="Start server without opening a window")
    parser.add_argument(
        "--foreground",
        action="store_true",
        help="Keep server attached in foreground (recommended for Windows/agent daemon runners)",
    )
    parser.add_argument("--shutdown", action="store_true", help="Stop running preview server")
    parser.add_argument("--json", action="store_true", help="Print JSON output")
    return parser


def main(argv: list[str] | None = None) -> int:
    configure_utf8_stdio()
    require_skill_integrity()
    args = build_parser().parse_args(argv)
    project_dir = Path(args.project_dir)

    if args.shutdown:
        return shutdown_live_watch(project_dir)

    if args.foreground:
        try:
            return run_foreground_watch(
                project_dir,
                port=args.port,
                width=args.width,
                height=args.height,
                open_window=not args.no_browser,
            )
        except Exception as exc:
            print(f"[ERROR] {exc}", file=sys.stderr)
            return 1

    try:
        info = start_live_watch(
            project_dir,
            port=args.port,
            width=args.width,
            height=args.height,
            open_window=not args.no_browser,
        )
    except Exception as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps(info, ensure_ascii=False, indent=2))
    else:
        print(f"[LIVE-WATCH] URL: {info['url']}")
        print(f"[LIVE-WATCH] Window: {info['window_mode']} (opened={info['window_opened']})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

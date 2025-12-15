from __future__ import annotations

import json
import os
import subprocess
from typing import Any, Dict, List


def _open_app(app_name: str) -> None:
    if not app_name:
        return
    # macOS: open -a "AppName"
    subprocess.run(["open", "-a", app_name], check=False)


def _open_url(url: str) -> None:
    if not url:
        return
    # macOS: open "https://example.com"
    subprocess.run(["open", url], check=False)


def _open_folder(path: str) -> None:
    if not path:
        path = "~"
    expanded = os.path.expanduser(path)
    subprocess.run(["open", expanded], check=False)


def _focus_app(app_name: str) -> None:
    if not app_name:
        return
    script = f'tell application "{app_name}" to activate'
    subprocess.run(["osascript", "-e", script], check=False)


def _close_front_app_window() -> None:
    # Send Cmd+W to the frontmost app to close the active window
    script = 'tell application "System Events" to keystroke "w" using command down'
    subprocess.run(["osascript", "-e", script], check=False)


def execute_actions(plan: Dict[str, Any]) -> str:
    """
    Execute a list of whitelisted desktop actions on macOS and
    return a short, friendly confirmation string to speak back.

    Expected schema (produced by the LLM):
        {
          "thought": "optional internal reasoning",
          "actions": [
            {"type": "open_app", "target": "Safari"},
            {"type": "open_url", "url": "https://www.youtube.com"},
            {"type": "open_folder", "path": "~/Downloads"},
            {"type": "focus_app", "target": "Safari"},
            {"type": "close_front_app"}
          ],
          "say": "D'accord, j'ouvre YouTube dans Safari."
        }
    """

    actions: List[Dict[str, Any]] = plan.get("actions") or []

    for action in actions:
        atype = (action.get("type") or "").lower()

        if atype == "open_app":
            _open_app(str(action.get("target", "")))
        elif atype == "open_url":
            _open_url(str(action.get("url", "")))
        elif atype == "open_folder":
            _open_folder(str(action.get("path", "")))
        elif atype == "focus_app":
            _focus_app(str(action.get("target", "")))
        elif atype == "close_front_app":
            _close_front_app_window()
        else:
            # Unknown / unsupported action type – ignore safely
            continue

    say = plan.get("say")
    if isinstance(say, str) and say.strip():
        return say.strip()

    # Fallback if LLM didn't provide a 'say' field.
    return "C'est fait."




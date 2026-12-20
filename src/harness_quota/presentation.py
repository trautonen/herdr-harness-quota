from __future__ import annotations

import math
import time
from typing import Any

from .history import is_integer
from .model import percentage

LABELS = {"claude": "cl", "codex": "cx", "cursor": "cr"}


def window_label(minutes: int) -> str:
    if minutes == 300:
        return "5h"
    if minutes == 10080:
        return "1w"
    if minutes % 10080 == 0:
        return f"{minutes // 10080}w"
    if minutes % 1440 == 0:
        return f"{minutes // 1440}d"
    if minutes % 60 == 0:
        return f"{minutes // 60}h"
    return f"{minutes}m"


def format_duration(seconds: float) -> str:
    minutes = math.ceil(seconds / 60)
    if minutes < 60:
        return f"{minutes}m"
    hours, minutes = divmod(minutes, 60)
    if hours < 24:
        return f"{hours}h{minutes}m" if minutes else f"{hours}h"
    days, hours = divmod(hours, 24)
    return f"{days}d{hours}h" if hours else f"{days}d"


def format_reset_suffix(window: dict[str, Any], now: float) -> str:
    resets_at = window.get("resetsAt")
    if window.get("estimated") is True or not is_integer(resets_at) or resets_at <= now:
        return ""
    return f"·{format_duration(resets_at - now)}"


def format_chip(
    provider: str,
    snapshot: dict[str, Any] | None,
    stale: bool = False,
    reset: str | None = None,
    now: float | None = None,
) -> str:
    if snapshot is None:
        return ""
    if now is None:
        now = time.time()
    parts = []
    windows = sorted(snapshot["windows"], key=lambda item: int(item.get("minutes", 0)))
    for window in windows:
        minutes = window.get("minutes")
        used = percentage(window.get("usedPercent"))
        if not isinstance(minutes, int) or used is None:
            continue
        remaining = 100 - used
        warning = "!" if remaining < 20 else ""
        label = "" if provider == "cursor" and len(windows) == 1 else window_label(minutes)
        suffix = format_reset_suffix(window, now) if label == reset else ""
        parts.append(f"{label}{remaining}%{warning}{suffix}")
    marker = "?" if stale else ""
    return f"{LABELS[provider]}{marker} {' '.join(parts)}" if parts else ""

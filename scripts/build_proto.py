"""Build the tap-through prototype data for the ARISE phone.

Reads ``hotspots.json`` (pixel rectangles measured on the 1206x2622 app
captures) and writes ``js/proto-data.js`` with rectangles as percentages, so
the page can lay tap targets over the real screenshots at any size.

Usage:
    python3 scripts/build_proto.py [path/to/hotspots.json]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple

SITE = Path(__file__).resolve().parent.parent
DEFAULT_SRC = SITE / "scripts" / "data" / "hotspots.json"
IMAGES = SITE / "images" / "work" / "arise"
OUT = SITE / "js" / "proto-data.js"
W, H = 1206, 2622

# Screens that sit at the root of a tab: moving between them cross-fades.
TAB_ROOTS = ["home", "home-wearable", "history", "progress", "profile"]
TITLES: Dict[str, str] = {
    "home": "Status", "home-power-levels": "Status", "history": "Hunt log",
    "progress": "Power analysis", "profile": "Hunter profile", "log-start": "Start a session",
    "log": "Training session", "scan": "Scan a screenshot", "exercise-picker": "Pick an exercise",
    "workout-detail": "Session detail", "lift-detail-e1rm": "Lift detail", "prs": "Records",
    "bodyweight": "Bodyweight", "achievements": "Achievements", "weekly-report": "Weekly report",
    "exertion": "Exertion", "condition": "Condition", "goals": "Goals", "goal-detail": "Goal",
    "goal-setup": "New goal", "workout-hr": "Session heart rate", "run-detail": "Run",
    "wearables-settings": "Integrations", "home-wearable": "Status", "condition-biometrics": "Condition",
    "directive": "Directive", "exertion-zones": "Exertion", "history-run": "Hunt log",
    "apple-health": "Apple Health", "goal-edit-target": "Edit goal", "goal-edit-deadline": "Edit goal",
    "goal-setup-list": "New goal", "goal-setup-exercise": "New goal", "goal-setup-review": "New goal",
}


# The captures include scrolled states of the same screen. These rectangles
# stand in for a scroll: tapping the lower (or upper) part of a screen moves
# to its scrolled capture. (x, y, w, h) in capture pixels.
SCROLLS: List[Tuple[str, str, str, Tuple[int, int, int, int]]] = [
    ("home", "home-power-levels", "down", (40, 1930, 1126, 440)),
    ("home-wearable", "home-power-levels", "down", (40, 1930, 1126, 440)),
    ("exertion", "exertion-zones", "down", (40, 1750, 1126, 620)),
    ("exertion-zones", "exertion", "up", (40, 190, 1126, 520)),
    ("condition", "condition-biometrics", "down", (40, 1700, 1126, 800)),
    ("condition-biometrics", "condition", "up", (40, 420, 1126, 700)),
    ("profile", "wearables-settings", "down", (40, 1900, 1126, 470)),
    ("wearables-settings", "profile", "up", (40, 190, 1126, 520)),
]
# The session detail was captured twice; send every link to the richer one.
REDIRECT: Dict[str, str] = {"workout-detail": "workout-hr"}


def pct(value: float, total: int) -> float:
    """Pixel value as a percentage of ``total``, two decimals."""
    return round(value / total * 100, 2)


def main() -> None:
    """Convert measured rectangles to percentages and write the data file."""
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_SRC
    raw: Dict[str, List[Dict[str, Any]]] = json.loads(src.read_text())
    screens: Dict[str, Any] = {}
    dropped = 0
    for name, spots in raw.items():
        key = name.rsplit(".", 1)[0]
        if not (IMAGES / f"{key}.webp").exists():
            continue
        hot = []
        for s in spots:
            to = str(s["goesTo"]).rsplit(".", 1)[0]
            to = REDIRECT.get(to, to)
            if to == key or not (IMAGES / f"{to}.webp").exists():
                dropped += 1
                continue
            hot.append({
                "l": s["label"], "to": to,
                "x": pct(s["x"], W), "y": pct(s["y"], H),
                "w": pct(s["w"], W), "h": pct(s["h"], H),
            })
        screens[key] = {"t": TITLES.get(key, key.replace("-", " ").title()), "hot": hot}
    for src_key, to, direction, (x, y, w, h) in SCROLLS:
        if src_key in screens and (IMAGES / f"{to}.webp").exists():
            screens[src_key]["hot"].append({
                "l": f"Scroll {direction}", "to": to, "s": direction,
                "x": pct(x, W), "y": pct(y, H), "w": pct(w, W), "h": pct(h, H),
            })
    data = {"start": "home", "tabs": TAB_ROOTS, "base": "/images/work/arise/", "screens": screens}
    OUT.write_text("window.ARISE_PROTO = " + json.dumps(data, separators=(",", ":")) + ";\n")
    total = sum(len(s["hot"]) for s in screens.values())
    print(f"{len(screens)} screens, {total} tap targets, {dropped} dropped (missing or self targets)")


if __name__ == "__main__":
    main()

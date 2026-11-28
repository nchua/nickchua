"""Build the scrolling, tap-through ARISE phone for the site.

Input is a folder of full-length app captures (1206 px wide, as tall as the
screen's content), the four tab-bar images, and ``screens.json`` describing
each screen's fixed chrome and tap targets. Output is:

- ``images/work/arise/long/*.webp``: the captures, resized for the web
- ``js/proto-data.js``: geometry as percentages, so the page can lay tap
  targets over the captures at any size

Usage:
    python3 scripts/build_proto.py [path/to/long]
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List

SITE = Path(__file__).resolve().parent.parent
DEFAULT_SRC = SITE.parent / "explorations" / "assets" / "arise" / "long"
DATA_COPY = SITE / "scripts" / "data" / "screens.json"
IMAGES = SITE / "images" / "work" / "arise" / "long"
OUT = SITE / "js" / "proto-data.js"
W, H = 1206, 2622  # capture width, and the height of one phone screen
WEB_WIDTH = 804

TAB_HOME: Dict[str, str] = {"status": "home", "hunt": "history", "power": "progress", "hunter": "profile"}
TITLES: Dict[str, str] = {
    "home": "Status", "history": "Hunt log", "progress": "Power analysis", "profile": "Hunter profile",
    "log-start": "Start a session", "log": "Training session", "scan": "Scan a screenshot",
    "exercise-picker": "Pick an exercise", "workout-hr": "Session detail", "run-detail": "Run",
    "lift-detail-e1rm": "Lift detail", "prs": "Records", "bodyweight": "Bodyweight",
    "achievements": "Achievements", "weekly-report": "Weekly report", "exertion": "Exertion",
    "condition": "Condition", "directive": "Directive", "goals": "Goals", "goal-detail": "Goal",
    "goal-edit-target": "Edit goal", "goal-edit-deadline": "Edit goal", "goal-setup": "New goal",
    "goal-setup-list": "New goal", "goal-setup-exercise": "New goal", "apple-health": "Apple Health",
    "goal-setup-review": "New goal", "muscle-recovery": "Muscle recovery", "notifications": "Notifications",
    "lift-detail-bench": "Lift detail", "lift-detail-deadlift": "Lift detail",
}


def pct(value: float, total: float) -> float:
    """``value`` as a percentage of ``total``, two decimals."""
    return round(value / total * 100, 2)


def rect(spot: Dict[str, Any], height: float) -> Dict[str, float]:
    """A pixel rectangle as percentages of the capture width and ``height``."""
    return {
        "x": pct(spot["x"], W), "y": pct(spot["y"], height),
        "w": pct(spot["w"], W), "h": pct(spot["h"], height),
    }


def to_webp(src: Path, dest: Path) -> None:
    """Resize a capture to the web width and write it as WebP."""
    subprocess.run(
        ["magick", str(src), "-resize", f"{WEB_WIDTH}x", "-quality", "84", str(dest)], check=True
    )


def main() -> None:
    """Convert captures and write the prototype data file."""
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_SRC
    raw: Dict[str, Any] = json.loads((src / "screens.json").read_text())
    DATA_COPY.parent.mkdir(exist_ok=True)
    shutil.copy2(src / "screens.json", DATA_COPY)

    if IMAGES.exists():
        shutil.rmtree(IMAGES)
    IMAGES.mkdir(parents=True)

    keys: List[str] = [k for k in raw if not k.startswith("_") and (src / f"{k}.png").exists()]
    screens: Dict[str, Any] = {}
    dropped = 0
    for key in keys:
        spec = raw[key]
        to_webp(src / f"{key}.png", IMAGES / f"{key}.webp")
        hot = []
        for s in spec.get("hot", []):
            if s["goesTo"] not in keys or s["goesTo"] == key:
                dropped += 1
                continue
            fixed = bool(s.get("fixed"))
            item: Dict[str, Any] = {"l": s["label"], "to": s["goesTo"], **rect(s, H if fixed else spec["h"])}
            if fixed:
                item["f"] = 1
            hot.append(item)
        screens[key] = {
            "t": TITLES.get(key, key.replace("-", " ").capitalize()),
            "r": round(spec["h"] / W, 4),
            "top": pct(spec.get("top", 0), H),
            "tab": spec.get("tab"),
            "hot": hot,
        }

    # Drop screens nothing links to, so no unused capture is published.
    seen: set[str] = set()
    queue = ["home"]
    while queue:
        key = queue.pop()
        if key in seen or key not in screens:
            continue
        seen.add(key)
        queue += [h["to"] for h in screens[key]["hot"]]
        if screens[key]["tab"]:
            queue += list(TAB_HOME.values())
    for key in [k for k in screens if k not in seen]:
        del screens[key]
        (IMAGES / f"{key}.webp").unlink()

    for tab in TAB_HOME:
        to_webp(src / f"tabbar-{tab}.png", IMAGES / f"tabbar-{tab}.webp")

    data = {
        "start": "home",
        "base": "/images/work/arise/long/",
        "roots": [v for v in TAB_HOME.values() if v in screens],
        "bar": rect(raw["_tabbar"], H),
        "items": [
            {"l": t["label"], "to": t["goesTo"], **rect(t, H)}
            for t in raw["_tabs"] if t["goesTo"] in screens
        ],
        "screens": screens,
    }
    OUT.write_text("window.ARISE_PROTO = " + json.dumps(data, separators=(",", ":")) + ";\n")
    total = sum(len(s["hot"]) for s in screens.values())
    scrolls = sum(1 for s in screens.values() if s["r"] > H / W + 0.01)
    print(f"{len(screens)} screens ({scrolls} scroll), {total} tap targets, {dropped} dropped")


if __name__ == "__main__":
    main()

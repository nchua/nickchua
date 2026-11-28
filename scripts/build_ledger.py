"""Build the commit ledger shown on the homepage.

Reads commit dates from the local project repositories and writes
``js/ledger-data.js``: one row per project with a commit count per ISO week.
Only dates and counts leave the repositories; no messages, authors or paths.

Usage:
    PROJECTS_ROOT=~/Desktop/AI python3 scripts/build_ledger.py
"""
from __future__ import annotations

import json
import os
import subprocess
from collections import Counter, defaultdict
from datetime import date, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple

ROOT = Path(os.environ.get("PROJECTS_ROOT", "~/Desktop/AI")).expanduser()
OUT = Path(__file__).resolve().parent.parent / "js" / "ledger-data.js"
SINCE = os.environ.get("LEDGER_SINCE", "2025-12-28")

# Top-level folder in the monorepo -> project key. First match wins per commit.
MONOREPO_PATHS: List[Tuple[str, str]] = [
    ("fitness-app", "arise"), ("backend", "arise"), ("ios", "arise"),
    ("Fitness", "arise"), ("fitness-app-mockups", "arise"),
    ("training-calendar", "arise"), ("GAMIFICATION_PLAN.md", "arise"),
    ("Caltrain App", "bayrail"), ("Photo App", "print"),
    ("chief-of-staff", "jarvis"), ("Jarvis", "jarvis"),
    ("travel-planning", "depart"),
    ("speed-reader", "holocron"), ("holocron", "holocron"),
]
# Stand-alone repositories -> project key.
REPOS: Dict[str, str] = {
    "speed-reader-v2": "holocron",
    "field-notes": "fieldnotes",
    "Book Company": "books",
    "personal-website/github-repo": "site",
}
ORDER = ["arise", "holocron", "bayrail", "print", "jarvis", "depart", "books", "fieldnotes", "site"]
NAMES = {
    "arise": "ARISE", "holocron": "Holocron", "bayrail": "Bay Rail", "print": "Print",
    "jarvis": "Jarvis", "depart": "Depart", "books": "Book Company",
    "fieldnotes": "Field Notes", "site": "This site",
}


def git(repo: Path, *args: str) -> str:
    """Run a read-only git command in ``repo`` and return stdout."""
    return subprocess.run(
        ["git", "-C", str(repo), *args], capture_output=True, text=True, check=True
    ).stdout


def monorepo_commits() -> List[Tuple[str, str]]:
    """Return (date, project) for each monorepo commit that maps to a project."""
    out = git(ROOT, "log", f"--since={SINCE}", "--name-only", "--format=@%as")
    rows: List[Tuple[str, str]] = []
    day: Optional[str] = None
    tops: List[str] = []

    def flush() -> None:
        """Credit the commit collected so far to the first project it touched."""
        if day is None:
            return
        for prefix, key in MONOREPO_PATHS:
            if prefix in tops:
                rows.append((day, key))
                return

    for line in out.splitlines():
        if line.startswith("@"):
            flush()
            day, tops = line[1:], []
        elif line.strip():
            tops.append(line.split("/", 1)[0])
    flush()
    return rows


def repo_commits(path: str, key: str) -> List[Tuple[str, str]]:
    """Return (date, project) for each commit in a stand-alone repository."""
    repo = ROOT / path
    if not (repo / ".git").exists():
        return []
    out = git(repo, "log", f"--since={SINCE}", "--format=%as")
    return [(d, key) for d in out.split()]


def week_start(day: str) -> date:
    """Monday of the week containing ``day`` (YYYY-MM-DD)."""
    d = date.fromisoformat(day)
    return d - timedelta(days=d.weekday())


def main() -> None:
    """Collect commits, bucket by week, write the data file."""
    commits = monorepo_commits()
    for path, key in REPOS.items():
        commits += repo_commits(path, key)

    by_week: Dict[str, Counter] = defaultdict(Counter)
    days: Dict[str, Set[str]] = defaultdict(set)
    for day, key in commits:
        by_week[key][week_start(day)] += 1
        days[key].add(day)

    if not commits:
        raise SystemExit(f"no commits found under {ROOT} since {SINCE}")
    first = min(week_start(d) for d, _ in commits)
    last = max(week_start(d) for d, _ in commits)
    weeks: List[date] = []
    w = first
    while w <= last:
        weeks.append(w)
        w += timedelta(days=7)

    projects = [
        {
            "key": k,
            "name": NAMES[k],
            "total": sum(by_week[k].values()),
            "days": len(days[k]),
            "weeks": [by_week[k].get(w, 0) for w in weeks],
        }
        for k in ORDER
        if by_week.get(k)
    ]
    data = {
        "from": first.isoformat(),
        "weeks": [w.isoformat() for w in weeks],
        "total": len(commits),
        "activeDays": len({d for d, _ in commits}),
        "projects": projects,
    }
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text("window.LEDGER = " + json.dumps(data, separators=(",", ":")) + ";\n")
    print(f"{data['total']} commits, {data['activeDays']} active days, {len(weeks)} weeks")
    for p in projects:
        print(f"  {p['name']:<13} {p['total']:>4} commits on {p['days']} days")


if __name__ == "__main__":
    main()

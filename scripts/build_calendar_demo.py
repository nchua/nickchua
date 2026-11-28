"""Build the no-login demo copy of the Training Calendar web app.

Copies the real app from the projects repo into ``projects/arise/calendar/``
and adds ``demo.js``, which answers the app's sync calls with generated demo
data. Visitors get the real interface with a synced week and never see the
sign-in step. The app's own files are copied unmodified except that the
service worker and install manifest are left out.

Usage:
    PROJECTS_ROOT=~/Desktop/AI python3 scripts/build_calendar_demo.py
"""
from __future__ import annotations

import os
import shutil
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent
SRC = Path(os.environ.get("PROJECTS_ROOT", "~/Desktop/AI")).expanduser() / "training-calendar"
OUT = SITE / "projects" / "arise" / "calendar"

SW_SNIPPET = '''if ("serviceWorker" in navigator) {
  navigator.serviceWorker.register("sw.js");
}'''

DEMO_JS = r'''/* Demo mode for the portfolio site. Loaded after sync.js and before app.js.
 * Nothing here talks to a server: the app's sync calls are answered with
 * generated demo data, so there is no sign-in step.
 *
 * The demo pins "now" to Sunday evening of the current week, so the week on
 * screen is always this week and always complete. */
(function () {
  "use strict";
  var RealDate = Date;
  var real = new RealDate();
  var sunday = new RealDate(real.getFullYear(), real.getMonth(), real.getDate() + ((7 - real.getDay()) % 7), 20, 0, 0);
  var FAKE = sunday.getTime();

  function DemoDate() {
    var args = Array.prototype.slice.call(arguments);
    if (!(this instanceof DemoDate)) { return new RealDate(FAKE).toString(); }
    var d = args.length ? new (Function.prototype.bind.apply(RealDate, [null].concat(args)))() : new RealDate(FAKE);
    Object.setPrototypeOf(d, DemoDate.prototype);
    return d;
  }
  DemoDate.prototype = Object.create(RealDate.prototype);
  DemoDate.prototype.constructor = DemoDate;
  DemoDate.now = function () { return FAKE; };
  DemoDate.parse = RealDate.parse;
  DemoDate.UTC = RealDate.UTC;
  window.Date = DemoDate;

  var WEEKS = 5; /* the demo is in week 5 of the plan */
  function iso(d) {
    return d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0") + "-" + String(d.getDate()).padStart(2, "0");
  }
  var thisMonday = new RealDate(sunday.getFullYear(), sunday.getMonth(), sunday.getDate() - 6);
  function monday(weeksAgo) {
    return new RealDate(thisMonday.getFullYear(), thisMonday.getMonth(), thisMonday.getDate() - weeksAgo * 7);
  }
  function day(mon, idx) {
    return iso(new RealDate(mon.getFullYear(), mon.getMonth(), mon.getDate() + idx));
  }
  function epley(w, r) { return Math.round(w * (1 + r / 30) * 10) / 10; }
  function exercise(name, weight, sets, reps) {
    var list = [];
    for (var i = 0; i < sets; i++) { list.push({ weight: weight, weight_unit: "lb", reps: reps, e1rm: epley(weight, reps) }); }
    return { name: name, sets: list, top_weight: weight, best_e1rm: epley(weight, reps) };
  }
  function run(mon, idx, miles, pace, hr, n) {
    var secs = Math.round(miles * pace);
    return {
      id: "demo-run-" + n + "-" + idx, local_date: day(mon, idx), day_index: idx,
      activity_type: "Outdoor Run", is_run: true, distance_miles: miles,
      duration_minutes: Math.round(secs / 60), duration_seconds: secs,
      pace_sec_per_mile: pace, avg_heart_rate: hr
    };
  }

  /* Plan weeks 1-5: mileage follows the plan's own ramp, week 4 is the cutback. */
  var MILES = [[1.8, 1.9, 3.2], [2.0, 2.1, 3.6], [2.2, 2.3, 4.0], [1.8, 1.9, 3.4], [2.5, 2.6, 4.5]];
  var PACE = [598, 592, 585, 588, 574];
  var HR = [154, 153, 151, 150, 149];
  var SQUAT = [235, 240, 245, 245, 255];
  var DEAD = [275, 280, 285, 285, 295];
  var BENCH = [180, 180, 185, 185, 190];
  var OHP = [110, 110, 115, 115, 120];

  var weeks = [];
  for (var n = 0; n < WEEKS; n++) {
    var mon = monday(WEEKS - 1 - n);
    var runs = [run(mon, 0, MILES[n][0], PACE[n] + 6, HR[n] - 3, n), run(mon, 2, MILES[n][1], PACE[n], HR[n], n), run(mon, 3, MILES[n][2], PACE[n] + 14, HR[n] + 2, n)];
    var lifts = [
      { id: "demo-lift-" + n + "-5", local_date: day(mon, 5), day_index: 5, name: "Squat Day", duration_minutes: 68, total_sets: 12,
        exercises: [exercise("Barbell Back Squat", SQUAT[n], 5, 5), exercise("Deadlift", DEAD[n], 4, 5), exercise("Leg Press", 360, 3, 12)] },
      { id: "demo-lift-" + n + "-6", local_date: day(mon, 6), day_index: 6, name: "Bench Day", duration_minutes: 62, total_sets: 16,
        exercises: [exercise("Barbell Bench Press", BENCH[n], 5, 5), exercise("Overhead Press", OHP[n], 4, 6), exercise("Barbell Row", 165, 4, 8), exercise("Close-Grip Bench Press", 145, 3, 10)] }
    ];
    weeks.push({
      week_start: iso(mon), lifts: lifts, runs: runs,
      run_miles: Math.round(runs.reduce(function (s, r) { return s + r.distance_miles; }, 0) * 10) / 10,
      lift_sessions: lifts.length, total_sets: 28
    });
  }
  var DATA = { weeks: weeks };

  /* Week numbers by rounding, so a daylight-saving week (an hour short)
   * can never floor the demo back to week 4. */
  var planMonday = monday(WEEKS - 1);
  window.planWeekNumber = function (weekMonday) {
    var n = Math.round((weekMonday - planMonday) / (7 * 86400000)) + 1;
    return n >= 1 ? n : null;
  };
  window.planStart = function () { return new RealDate(planMonday.getTime()); };
  try { localStorage.setItem("tc.planStart", iso(planMonday)); } catch (e) { /* storage blocked: the overrides above still hold */ }
  Sync.connected = function () { return true; };
  Sync.fetchWeekly = function () { return Promise.resolve(DATA); };
  Sync.cachedWeekly = function () { return { ts: FAKE, data: DATA }; };
  Sync.login = function () { return Promise.resolve(); };
  Sync.logout = function () {};
  Sync.expireSession = function () {};
})();
'''

DEMO_CSS = '''
/* Demo mode: there is nothing to disconnect from. */
.report-actions { display: none !important; }
'''


def main() -> None:
    """Copy the app, strip install plumbing, add the demo layer."""
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    for name in ("style.css", "data.js", "sync.js"):
        shutil.copy2(SRC / name, OUT / name)
    shutil.copytree(SRC / "fonts", OUT / "fonts")
    (OUT / "icons").mkdir()
    shutil.copy2(SRC / "icons" / "icon-192.png", OUT / "icons" / "icon-192.png")

    app = (SRC / "app.js").read_text()
    if SW_SNIPPET not in app:
        raise SystemExit("app.js changed: service worker snippet not found")
    (OUT / "app.js").write_text(app.replace(SW_SNIPPET, "/* demo copy: no service worker */"))

    html = (SRC / "index.html").read_text()
    html = "\n".join(
        line for line in html.splitlines()
        if 'rel="manifest"' not in line and "apple-touch-icon" not in line
    )
    marker = '<script src="app.js"></script>'
    if marker not in html:
        raise SystemExit("index.html changed: app.js script tag not found")
    html = html.replace(marker, '<script src="demo.js"></script>\n' + marker)
    html = html.replace("</head>", '<meta name="robots" content="noindex">\n</head>')
    (OUT / "index.html").write_text(html + "\n")
    (OUT / "demo.js").write_text(DEMO_JS)
    with (OUT / "style.css").open("a") as css:
        css.write(DEMO_CSS)
    print(f"wrote {OUT.relative_to(SITE)} ({sum(1 for _ in OUT.rglob('*') if _.is_file())} files)")


if __name__ == "__main__":
    main()

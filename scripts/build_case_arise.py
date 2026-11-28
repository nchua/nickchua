"""Assemble projects/arise/index.html from the homepage shell.

The page shell (head, header, footer) is taken from index.html so the two
never drift. Sections that depend on a capture are left out when the image
is missing, so the page never ships a broken frame.

Usage:
    python3 scripts/build_case_arise.py
"""
from __future__ import annotations

from pathlib import Path
from typing import List, Tuple

SITE = Path(__file__).resolve().parent.parent
IMG = SITE / "images" / "work" / "arise"


HOME_DESCRIPTION = "Nick Chua. AI at Brex, Bay Area. Projects I have built and shipped, and the essays behind them."
CASE_DESCRIPTION = (
    "ARISE: the workout app I built for myself. It plans toward strength goals, pulls from WHOOP "
    "and Apple Watch, and keeps the record of every lift."
)


def swap(text: str, old: str, new: str) -> str:
    """Replace ``old`` with ``new``, failing loudly if the homepage shell changed."""
    if old not in text:
        raise SystemExit(f"homepage shell changed: {old[:40]!r} not found")
    return text.replace(old, new)


def has(name: str) -> bool:
    """True when the capture ``name`` exists as a published image."""
    return (IMG / f"{name}.webp").exists()


def phone(name: str, label: str, caption: str, alt: str = "") -> str:
    """A small phone frame with one capture and a caption."""
    if not has(name):
        return ""
    alt = alt or f"ARISE app, {label.lower()} screen"
    return f'''                    <figure>
                        <div class="device-body"><div class="device-screen"><img src="/images/work/arise/{name}.webp" alt="{alt}" width="804" height="1748" loading="lazy"></div></div>
                        <figcaption><b>{label}</b>{caption}</figcaption>
                    </figure>'''


def phones(items: List[Tuple[str, str, str]]) -> str:
    """A row of phone frames for the captures that exist."""
    return "\n".join(p for p in (phone(*i) for i in items) if p)


def main() -> None:
    """Write the case study page."""
    home = (SITE / "index.html").read_text()
    head = home[: home.index("<main>")]
    head = swap(head, "<title>Nick Chua</title>", "<title>ARISE &middot; Nick Chua</title>")
    head = swap(head, HOME_DESCRIPTION, CASE_DESCRIPTION)
    foot = home[home.index("</main>"):].replace('<script src="/js/ledger-data.js"></script>\n', "")

    goal_shot = "goal-detail" if has("goal-detail") else "weekly-report"
    wear = phones([
        ("condition", "Condition", "Recovery, sleep, HRV and training load, each tagged with where it came from."),
        ("workout-hr", "Lifting", "Heart rate and strain for the session, and an average for every set."),
        ("run-detail", "Running", "A run straight off the watch: pace, heart rate, zones and mile splits."),
        ("exertion", "Exertion", "Strain and volume by week, so a hard month is visible as a hard month."),
        ("wearables-settings", "Sources", "Apple Health and WHOOP, connected once."),
    ])
    extra_plan = phones([
        ("goal-setup-exercise", "Pick the lift", "Any exercise in the catalog."),
        ("goal-edit-deadline", "Pick the date", "A deadline turns a wish into a rate."),
        ("goals", "Keep a few", "Up to five goals at once. More than that and none of them are goals."),
        ("weekly-report", "Check in", "Every week: where you are, where you need to be, and the gap."),
    ])

    body = f'''<main>
        <div class="container container--wide">
            <div class="case-hero">
                <header class="case-head">
                    <p class="micro"><a href="/#work">&larr; Work</a> &nbsp;&middot;&nbsp; 001 &middot; Case study</p>
                    <h1>ARISE<span class="stop">.</span></h1>
                    <p class="lede">The workout app I built for myself. It helps me plan towards strength goals, integrates with my WHOOP and Apple Watch, and acts as the system of record for my lifts. That&rsquo;s it right here. Scroll it and tap around.</p>
                </header>
                <div class="device" data-proto="home">
                    <div class="device-body">
                        <div class="device-screen proto-screen" data-proto-screen>
                            <img class="proto-fallback" src="/images/work/arise/home.webp" alt="ARISE status screen" width="804" height="1748">
                        </div>
                    </div>
                    <div class="proto-bar">
                        <p class="micro">On screen &middot; <b data-proto-label aria-live="polite">Status</b></p>
                        <button class="proto-reset" type="button" data-proto-reset>Start over</button>
                    </div>
                    <p class="proto-invite">Real screens from the current build, on a demo account.</p>
                </div>
            </div>

            <hr class="rule">
            <dl class="facts">
                <div><dt>Role</dt><dd>All of it. Product, design, iOS, backend, ops.</dd></div>
                <div><dt>Timeline</dt><dd>January 2026 to now</dd></div>
                <div><dt>Stack</dt><dd>SwiftUI, FastAPI, Postgres, Claude Vision, HealthKit, WHOOP</dd></div>
                <div><dt>Status</dt><dd>On my phone every day. App Store submission in progress.</dd></div>
            </dl>
            <hr class="rule">

            <section class="case-section">
                <p class="micro">Why I built it</p>
                <h2 class="section-title">Most workout apps didn&rsquo;t fit.</h2>
                <p>Most workout apps are either over-engineered, under-engineered, or not suited to my purposes. I wanted one that helped me plan towards strength goals, integrated with my WHOOP and Apple Watch, and acted as a system of record for my exercises.</p>
                <p>It needed to work seamlessly across my apps, with as little coordination tax as possible between the different systems I use.</p>
                <p>The first important feature was the ability to transfer workouts I had already logged in WHOOP into my app, since WHOOP was my default place to log sets and weights. I take a screenshot of the workout, the app reads the exercises, sets, reps and weights off it, and I fix anything it got wrong before it saves.</p>
                <p>To be honest, I&rsquo;ve only ever gone in one direction, WHOOP into my app. I&rsquo;ve found that to be more consistent than trying to port workouts from my app into WHOOP for strain tracking.</p>
            </section>

            <section class="case-section">
                <p class="micro">Small touches</p>
                <h2 class="section-title">The things that made it fit.</h2>
                <p>There are small touches in the app that made it fit what I wanted.</p>
                <ol class="touches">
                    <li>
                        <svg class="touch-svg" viewBox="0 0 240 120" aria-hidden="true">
                            <rect class="t-box" x="10" y="12" width="220" height="28" rx="3"/>
                            <text class="t-lab" x="22" y="30">SET 2</text><text class="t-txt" x="196" y="31" text-anchor="end">205 &times; 5</text>
                            <path class="t-tick" d="M206 26 l4 4 l8 -9"/>
                            <circle class="t-dot" cx="26" cy="64" r="3"/><text class="t-lab" x="36" y="68">REST</text>
                            <text class="t-big" x="22" y="104" data-rest>1:30</text>
                        </svg>
                        <b>Rest timer</b>
                        <span>An automatic timer between sets, so you know how much you rested.</span>
                    </li>
                    <li>
                        <svg class="touch-svg" viewBox="0 0 240 120" aria-hidden="true">
                            <path class="t-line t-draw" pathLength="1" d="M22 22 H14 V98 H22"/>
                            <g class="t-in"><rect class="t-box" x="30" y="12" width="200" height="28" rx="3"/><text class="t-lab t-acc" x="42" y="30">A</text><text class="t-txt" x="58" y="31">Bench Press</text></g>
                            <text class="t-lab t-in t-d2" x="42" y="64">SUPERSET &middot; ROUND 1</text>
                            <g class="t-in t-d1"><rect class="t-box" x="30" y="80" width="200" height="28" rx="3"/><text class="t-lab t-acc" x="42" y="98">B</text><text class="t-txt" x="58" y="99">Barbell Row</text></g>
                        </svg>
                        <b>Supersets</b>
                        <span>Easy to set up, with two exercises or more.</span>
                    </li>
                    <li>
                        <svg class="touch-svg" viewBox="0 0 240 120" aria-hidden="true">
                            <rect class="t-box" x="10" y="12" width="220" height="28" rx="3"/>
                            <text class="t-lab" x="22" y="30">SET 1</text><text class="t-txt" x="196" y="31" text-anchor="end">225 &times; 5</text>
                            <path class="t-tick t-draw" pathLength="1" d="M206 26 l4 4 l8 -9"/>
                            <g class="t-in t-d1"><text class="t-lab" x="22" y="68">E1RM</text><text class="t-big" x="22" y="104">262.5</text></g>
                            <g class="t-in t-d2"><rect class="t-chip" x="150" y="84" width="40" height="22" rx="3"/><text class="t-chiptxt" x="170" y="99" text-anchor="middle">PR</text></g>
                        </svg>
                        <b>E1RM after every lift</b>
                        <span>An estimated one-rep max for each set, so any two sets can be compared.</span>
                    </li>
                    <li>
                        <svg class="touch-svg" viewBox="0 0 240 120" aria-hidden="true">
                            <path class="t-rule" d="M12 106 H228"/>
                            <path class="t-line t-acc-s t-draw" pathLength="1" d="M12 78 L48 72 L84 74 L120 58 L156 50 L196 34"/><text class="t-lab t-in t-d2" x="202" y="38">DL</text>
                            <path class="t-line t-draw t-d1" pathLength="1" d="M12 90 L48 86 L84 80 L120 76 L156 66 L196 58"/><text class="t-lab t-in t-d2" x="202" y="62">SQ</text>
                            <path class="t-line t-draw t-d1" pathLength="1" d="M12 100 L48 98 L84 94 L120 92 L156 88 L196 82"/><text class="t-lab t-in t-d2" x="202" y="86">BP</text>
                            <text class="t-lab t-in t-d3" x="12" y="22">+ ADD A LIFT</text>
                        </svg>
                        <b>Big three progression</b>
                        <span>Progression statistics for squat, bench and deadlift, plus the ability to add the rest.</span>
                    </li>
                    <li>
                        <svg class="touch-svg" viewBox="0 0 240 120" aria-hidden="true">
                            <path class="t-rule" d="M12 96 H228"/>
                            <rect class="t-bar" x="18" y="56" width="20" height="40"/><rect class="t-bar t-d1" x="48" y="40" width="20" height="56"/><rect class="t-bar" x="78" y="90" width="20" height="6"/><rect class="t-bar t-bar--on t-d2" x="108" y="26" width="20" height="70"/><rect class="t-bar t-d1" x="138" y="64" width="20" height="32"/><rect class="t-bar t-d2" x="168" y="46" width="20" height="50"/><rect class="t-bar" x="198" y="90" width="20" height="6"/>
                            <text class="t-lab" x="28" y="112" text-anchor="middle">M</text><text class="t-lab" x="58" y="112" text-anchor="middle">T</text><text class="t-lab" x="88" y="112" text-anchor="middle">W</text><text class="t-lab" x="118" y="112" text-anchor="middle">T</text><text class="t-lab" x="148" y="112" text-anchor="middle">F</text><text class="t-lab" x="178" y="112" text-anchor="middle">S</text><text class="t-lab" x="208" y="112" text-anchor="middle">S</text>
                        </svg>
                        <b>Weekly stats</b>
                        <span>Across lifts, exertion, measurements and records.</span>
                    </li>
                </ol>
                <h3 class="sub">What E1RM is</h3>
                <p>E1RM is an estimated one-rep max. The app uses the Epley formula, <code>weight &times; (1 + reps / 30)</code>, to turn every set into one number. Beat your best on that number and it counts as a PR.</p>
                <p>This is the same calculation the server runs when a set is saved. Try it.</p>
                <div class="calc" data-calc>
                    <div class="calc-inputs">
                        <div><label for="calc-w">Weight</label><input id="calc-w" data-calc-weight type="number" inputmode="decimal" min="1" step="2.5" value="225"></div>
                        <div><label for="calc-r">Reps</label><input id="calc-r" data-calc-reps type="number" inputmode="numeric" min="1" max="30" step="1" value="5"></div>
                    </div>
                    <div class="calc-out" aria-live="polite"><b data-calc-out>262.5</b><span data-calc-line></span></div>
                </div>
                <p>225 for 5 comes out to 262.5. 205 for 8 comes out to 259.7. Without the number I couldn&rsquo;t tell you which set was better.</p>
            </section>

            <section class="case-section" id="plan">
                <p class="micro">Goals into plans</p>
                <h2 class="section-title">A goal is not a plan.</h2>
                <p>&ldquo;Squat 365&rdquo; is a goal. It doesn&rsquo;t tell me what to do on a Tuesday. I wanted the app to help me plan towards the number, so the goal turns into a weekly rate, the rate turns into a week of training, and what I actually did gets checked against it. That runs across two apps.</p>
                <div class="loop">
                    <figure>
                        <div class="device-body"><div class="device-screen"><img src="/images/work/arise/{goal_shot}.webp" alt="ARISE goal tracking: current estimated max against the target, weeks remaining and the weekly gain required" width="804" height="1748" loading="lazy"></div></div>
                        <figcaption><b>ARISE &middot; iOS</b>The goal: 362 by January 31. That&rsquo;s 33 pounds in nine weeks.</figcaption>
                    </figure>
                    <div class="loop-wire">
                        <svg viewBox="0 0 300 56" preserveAspectRatio="none" aria-hidden="true">
                            <path class="track" d="M0 18 H300"/><path class="beam" pathLength="1" d="M0 18 H300"/>
                            <path class="track" d="M300 38 H0"/><path class="beam beam--back" pathLength="1" d="M0 38 H300"/>
                        </svg>
                        <ol class="loop-steps">
                            <li><span class="e-no">01</span><span><b>Set the goal.</b> A lift, a number, a date.</span></li>
                            <li><span class="e-no">02</span><span><b>Get the rate.</b> The app works out what you have to gain per week to make it, and how often to train the lift.</span></li>
                            <li><span class="e-no">03</span><span><b>Follow the week.</b> The calendar says what today is: squat day, long run, or rest.</span></li>
                            <li><span class="e-no">04</span><span><b>Just train.</b> Lifts come from the app, runs come from the watch. Days check themselves off.</span></li>
                            <li><span class="e-no">05</span><span><b>Read the verdict.</b> On pace, behind, or ahead. Weekly in the app, daily on the calendar.</span></li>
                        </ol>
                    </div>
                    <figure>
                        <div class="device-body"><div class="device-screen">
                            <div class="live-frame" data-live-frame><iframe src="/projects/arise/calendar/" title="Training Calendar web app, running on demo data" loading="lazy"></iframe></div>
                        </div></div>
                        <figcaption><b>Training Calendar &middot; web</b>Not a screenshot. It&rsquo;s the app itself on demo data, so tap the pace strip, switch phases, check off a day.</figcaption>
                    </figure>
                </div>
                <p class="verdict"><span>WK 5</span><span>9.6 / 10.4 MI</span><span>2 LIFTS</span><span class="is-call">On pace</span></p>
                <p class="verdict-note">That strip sits at the top of the calendar. It pro-rates mid-week, so on a Wednesday it compares you against where Wednesday should be.</p>
                <h3 class="sub">Why a second app?</h3>
                <p>The calendar is a web app that lives on my home screen next to ARISE. It logs into the same backend, pulls what I actually did, and lays it over what I planned to do. I could have crammed it into the iOS app. I didn&rsquo;t, because a training plan changes weekly and I wanted to edit one file and push, not ship a build.</p>
                <p>To be clear about where the line is today: the iOS app owns the goal, the weekly pace check and a daily nudge. The week-by-week plan lives in the calendar.</p>
                <p>The strip can also tell me to slow down. If my mileage ramps faster than the plan, it reads <code>AHEAD &middot; EASE UP</code>.</p>
{('                <div class="shots">' + chr(10) + extra_plan + chr(10) + '                </div>') if extra_plan else ''}
            </section>

            <section class="case-section" id="wearables">
                <p class="micro">WHOOP and Apple Watch</p>
                <h2 class="section-title">The watch does the logging.</h2>
                <p>I didn&rsquo;t want to enter anything a device already knows. The app integrates with both my WHOOP and my Apple Watch, and each one fills in a different part of the record.</p>
                <div class="pulse" data-pulse></div>
                <p class="pulse-caption">An illustration of the idea. The watch records heart rate all session. The app knows when each set started and ended, so every sample inside that window belongs to that set. Average and peak, per set.</p>
                <p>The same set at a lower heart rate is progress too, and weight and reps alone don&rsquo;t show it.</p>
                <div class="sources">
                    <div>
                        <p class="micro">Source one</p>
                        <h3>WHOOP</h3>
                        <p>Connect once and the backend pulls strain, recovery, sleep, HRV and resting heart rate. A WHOOP workout is matched to the session you logged by time overlap, and it only fills in what&rsquo;s empty. It never overwrites something you entered.</p>
                    </div>
                    <div>
                        <p class="micro">Source two</p>
                        <h3>Apple Watch</h3>
                        <p>Through Apple Health. A run arrives as a finished session with distance, pace and mile splits, which is how the calendar knows my mileage without me touching it. For lifting, the watch supplies the raw heart rate that gets split across sets.</p>
                    </div>
                </div>
{('                <div class="shots">' + chr(10) + wear + chr(10) + '                </div>') if wear else ''}
                <h3 class="sub">Condition</h3>
                <p>All of it rolls up into Condition, the gauge on the home screen. Recovery is 30% of the score, muscle freshness 25%, sleep 15%, and training load, resting heart rate and HRV split the rest.</p>
                <p>If an input is missing, say there is no watch connected, it doesn&rsquo;t count as a zero. Its weight goes to the inputs that are there, so the score still works with nothing connected.</p>
            </section>

            <section class="case-section">
                <p class="micro">How it is built</p>
                <h2 class="section-title">One server does the math.</h2>
                <p>XP, rank, one-rep max and PRs are all computed on the server. Because the phone doesn&rsquo;t have to compute what a workout was worth, we have a consistent measurement across the board.</p>
                <div class="system">
                    <svg viewBox="0 0 1040 300" role="img" aria-label="System diagram: WHOOP, Apple Watch and gym app screenshots feed the iOS app and the backend. The backend on Railway uses Postgres and Claude Vision, and serves the training calendar and an owner console.">
                        <defs><marker id="ah" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path class="arrow" d="M0 0 L8 4 L0 8z"/></marker></defs>
                        <rect class="box" x="1" y="1" width="200" height="74"/><text class="s" x="18" y="27">Runs, heart rate</text><text class="t" x="18" y="53">Apple Watch</text>
                        <rect class="box" x="1" y="113" width="200" height="74"/><text class="s" x="18" y="139">Recovery, sleep, strain</text><text class="t" x="18" y="165">WHOOP</text>
                        <rect class="box" x="1" y="225" width="200" height="74"/><text class="s" x="18" y="251">Any gym app</text><text class="t" x="18" y="277">A screenshot</text>
                        <rect class="box" x="290" y="96" width="200" height="108"/><text class="s" x="308" y="124">SwiftUI &middot; 31k lines</text><text class="t" x="308" y="152">iOS app</text><text class="s" x="308" y="180">Renders, never decides</text>
                        <rect class="box box--core" x="580" y="96" width="200" height="108"/><text class="s" x="598" y="124">FastAPI &middot; Railway</text><text class="t" x="598" y="152">Backend</text><text class="s" x="598" y="180">127 endpoints &middot; 1,026 tests</text>
                        <rect class="box" x="868" y="1" width="171" height="74"/><text class="s" x="884" y="27">51 migrations</text><text class="t" x="884" y="53">Postgres</text>
                        <rect class="box" x="868" y="113" width="171" height="74"/><text class="s" x="884" y="139">Plan against actuals</text><text class="t" x="884" y="165">Training Calendar</text>
                        <rect class="box" x="868" y="225" width="171" height="74"/><text class="s" x="884" y="251">Audit, limits, settings</text><text class="t" x="884" y="277">Owner console</text>
                        <path class="wire" marker-end="url(#ah)" d="M201 38 C250 38 245 126 288 126"/>
                        <path class="wire" marker-end="url(#ah)" d="M201 262 C250 262 245 174 288 174"/>
                        <path class="wire" marker-end="url(#ah)" d="M201 150 C240 150 240 222 300 222 L560 222 C600 222 610 215 630 206"/>
                        <path class="wire" marker-end="url(#ah)" marker-start="url(#ah)" d="M492 150 L578 150"/>
                        <path class="wire" marker-end="url(#ah)" d="M780 130 C830 130 820 38 866 38"/>
                        <path class="wire" marker-end="url(#ah)" d="M780 150 L866 150"/>
                        <path class="wire" marker-end="url(#ah)" d="M780 170 C830 170 820 262 866 262"/>
                    </svg>
                </div>
                <dl class="parts">
                    <div><dt>iOS app</dt><dd>SwiftUI, about 31,000 lines. It logs workouts, shows progress and reads Apple Health. It sends what happened to the server and displays what comes back.</dd></div>
                    <div><dt>Backend</dt><dd>FastAPI and Postgres, hosted on Railway. 127 endpoints, 1,026 tests and 51 database migrations. A push to the main branch deploys it.</dd></div>
                    <div><dt>Screenshots</dt><dd>The image goes to the server, Claude reads the exercises, sets, reps and weights, and each exercise is matched to the catalog. I see the result and can edit it before it saves.</dd></div>
                    <div><dt>WHOOP</dt><dd>Connected once from the app. After that the server pulls workouts, recovery and sleep on its own and matches each workout to the session I logged by time.</dd></div>
                    <div><dt>Apple Watch</dt><dd>The phone reads runs and heart rate from Apple Health and sends them up. Runs become their own sessions. Heart rate gets attached to the sets it happened during.</dd></div>
                    <div><dt>Training Calendar</dt><dd>A plain web app with the same login. It asks the server what I did this week and lays it over the plan.</dd></div>
                    <div><dt>Spending limit</dt><dd>Every screenshot scan is a paid call to a vision model, so there is a daily ceiling across all users. Past it, the app says to try again later and nobody loses a scan.</dd></div>
                </dl>
            </section>

            <section class="case-section">
                <p class="micro">The hard parts</p>
                <h2 class="section-title">Things that annoyed me to build.</h2>
                <div class="stories">
                    <article class="story">
                        <span class="e-no">01</span>
                        <div>
                            <h3>Supersets kept crashing the app after I submitted a workout.</h3>
                            <p>The app crashed every time I finished a workout and submitted it. The first hypothesis was the server, that it was sending back something the app couldn&rsquo;t read. It turned out that wasn&rsquo;t what was breaking. The backend tests passed and the response read in fine.</p>
                            <p>What was actually breaking was on the screen. Every row on the logging screen was tied to its position in a list, as in &ldquo;the third exercise.&rdquo; Submitting empties that list while the rows are still showing, so a row would go looking for a third exercise that was no longer there. Supersets were the worst case because a superset row was two positions deep: which exercise, then which round.</p>
                            <p>The fix was to tie every row to an id and not a position. After that it continued to break, and the reason was embarrassing. The fix had been written and never merged, so every new build still had the old code.</p>
                            <p>It&rsquo;s merged now, along with a check that rejects the old pattern before it can get back in. That check found the same bug in two more places in the screenshot editor.</p>
                        </div>
                    </article>
                    <article class="story">
                        <span class="e-no">02</span>
                        <div>
                            <h3>Getting workout data from screenshots was inconsistent at the start.</h3>
                            <p>The first problem was dates. The app kept putting WHOOP workouts on the wrong day. The first hypothesis was the prompt, so I rewrote it to tell the model exactly where on the screen to look for the date. It still got dates wrong. Then I tried reading the date from the photo&rsquo;s own metadata, which was better and still not reliable. What worked was a date picker. I pick the day, and the app uses my answer over the model&rsquo;s guess.</p>
                            <p>Later, every upload started failing outright, and I assumed the prompt again. It wasn&rsquo;t the prompt. The app was labeling every image as a JPEG because of how it named the file, but the photo picker often hands back a PNG, and the model rejects an image whose label doesn&rsquo;t match its contents.</p>
                            <p>The secret to processing the screenshot was actually to look at the file itself to see what type it is, and not trust the name. After fixing that it started working far more consistently.</p>
                        </div>
                    </article>
                </div>
            </section>

            <section class="case-section">
                <p class="micro">What is next</p>
                <h2 class="section-title">The App Store, then the plan.</h2>
                <p>So far I&rsquo;m the only user. The App Store submission is the next step.</p>
                <p>After that I want the app to write the plan itself. Today I write the training plan and the calendar tracks it. The server can already turn a plan into concrete sets, and it has a guard against doing too much too soon. The iPhone screens for it don&rsquo;t exist yet.</p>
            </section>

            <div class="case-next">
                <a class="btn" href="mailto:nick@nickchua.me?subject=ARISE">Ask me about it</a>
                <a class="text-link" href="/#work">Back to all work &rarr;</a>
            </div>
        </div>
    '''
    out = SITE / "projects" / "arise" / "index.html"
    out.write_text(head + body + foot)
    print(f"wrote {out.relative_to(SITE)}; goal shot: {goal_shot}")


if __name__ == "__main__":
    main()

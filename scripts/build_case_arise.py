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
    "ARISE: a strength app that treats lifting like an RPG. How a goal becomes a weekly plan, "
    "how WHOOP and Apple Watch feed it, and what broke along the way."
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
                    <p class="lede">A strength app that treats lifting like an RPG. I designed it, built the iOS app and the backend, and I run it in production. That&rsquo;s it right here. Go ahead, scroll it and tap around.</p>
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
                <h2 class="section-title">Exercise has a gratification problem.</h2>
                <p>In 2019 I wrote <a class="inline" href="/articles/bear-case-peloton.html">the bear case for Peloton</a>. Buried in that essay is a line I still believe:</p>
                <blockquote>Exercise is a prime example of delayed gratification. Suffer in the short term, feel good in the long run.<cite>Me, September 2019</cite></blockquote>
                <p>Most people quit somewhere inside that gap. To me, the whole job of a fitness product is to close it.</p>
                <p>Lifting has the worst version of the problem. You can add twenty pounds to your squat over three months and nothing about your Tuesday tells you it happened. The bar is still heavy. You still feel slow. So why would you keep going?</p>
                <p>ARISE is my answer. Every set is worth XP. Every PR moves your rank, from E at the bottom to S at the top. The reward shows up the same day as the suffering.</p>
                <p>I am a big fan of gamification (I said the same thing about the Apple Watch in that essay), but points are only worth something if the math underneath is honest. So that&rsquo;s where I started.</p>
            </section>

            <section class="case-section">
                <p class="micro">The math</p>
                <h2 class="section-title">One number for every set.</h2>
                <p>Is 225 for 5 better than 205 for 8? You can&rsquo;t tell by looking, and that&rsquo;s the problem. If you can&rsquo;t compare two sets, you can&rsquo;t know if you&rsquo;re getting stronger.</p>
                <p>The app reduces every set to an estimated one-rep max using the Epley formula, <code>weight &times; (1 + reps / 30)</code>. Beat your best on that number and it&rsquo;s a PR. No judgment calls.</p>
                <p>This is the same calculation the server runs when a set is saved. Try it.</p>
                <div class="calc" data-calc>
                    <div class="calc-inputs">
                        <div><label for="calc-w">Weight</label><input id="calc-w" data-calc-weight type="number" inputmode="decimal" min="1" step="2.5" value="225"></div>
                        <div><label for="calc-r">Reps</label><input id="calc-r" data-calc-reps type="number" inputmode="numeric" min="1" max="30" step="1" value="5"></div>
                    </div>
                    <div class="calc-out" aria-live="polite"><b data-calc-out>262.5</b><span data-calc-line></span></div>
                </div>
                <p>(For the record, 225 for 5 wins, 262.5 to 259.7. Closer than you&rsquo;d guess.)</p>
            </section>

            <section class="case-section" id="plan">
                <p class="micro">Goals into plans</p>
                <h2 class="section-title">A goal is not a plan.</h2>
                <p>&ldquo;Squat 365&rdquo; is a goal. It tells me nothing about what to do on a Tuesday. I believe this is where most fitness apps quietly give up: they will happily store your goal and then leave the hard part to you.</p>
                <p>So I built the rest of the chain, and it runs across two apps.</p>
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
                <p>My favorite verdict is the one that tells me to slow down. If my mileage ramps faster than the plan, the strip reads <code>AHEAD &middot; EASE UP</code>. Obviously that sounds backwards for a motivation app. But I got hurt in 2024 doing exactly that, and nothing I owned said a word.</p>
{('                <div class="shots">' + chr(10) + extra_plan + chr(10) + '                </div>') if extra_plan else ''}
            </section>

            <section class="case-section" id="wearables">
                <p class="micro">WHOOP and Apple Watch</p>
                <h2 class="section-title">The watch does the logging.</h2>
                <p>The best data is the data you didn&rsquo;t have to enter. I already wear a WHOOP and an Apple Watch, and both of them know more about my workout than I could ever type. So ARISE listens to both.</p>
                <div class="pulse" data-pulse></div>
                <p class="pulse-caption">An illustration of the idea. The watch records heart rate all session. The app knows when each set started and ended, so every sample inside that window belongs to that set. Average and peak, per set.</p>
                <p>Why bother? Because the same set at a lower heart rate is progress too, and no amount of staring at weight and reps will show it to you.</p>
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
                <h3 class="sub">One number for &ldquo;should I go hard today?&rdquo;</h3>
                <p>All of it rolls up into Condition, the gauge on the home screen. Recovery is 30% of the score, muscle freshness 25%, sleep 15%, and training load, resting heart rate and HRV split the rest.</p>
                <p>So what happens if you don&rsquo;t own a watch? This was the part I had to be careful with. A missing input doesn&rsquo;t count as a zero. It hands its weight to the inputs you do have, so the score still means something on day one with nothing connected.</p>
            </section>

            <section class="case-section">
                <p class="micro">How it is built</p>
                <h2 class="section-title">The phone renders. The server decides.</h2>
                <p>XP, rank, one-rep max and PRs are all computed on the server. The phone never decides what a workout was worth. Here&rsquo;s why: if both sides do the math, sooner or later they disagree, and then which one is right?</p>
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
                <p>The screenshot path is the one I&rsquo;m proudest of. Nobody switches apps if switching means retyping two years of workouts. So you hand ARISE a screenshot from whatever you already use, Claude reads the exercises, sets, reps and weights, and you fix anything it got wrong before it saves.</p>
            </section>

            <section class="case-section">
                <p class="micro">What went wrong</p>
                <h2 class="section-title">Three things that broke.</h2>
                <p>Anyone can list features. I think you learn more about how someone builds from what broke and what they changed afterward.</p>
                <div class="stories">
                    <article class="story">
                        <span class="e-no">01</span>
                        <div>
                            <h3>The build was green. The code was wrong.</h3>
                            <p>The iOS app keeps its own copy of what the server sends back. I added the heart rate import, the build passed, and nineteen checks passed with it. It was still wrong. The app was missing a field the server sends and expecting one the server never sends.</p>
                            <p>How did that get through? Every check compared the app against my description of the server, not against the server. The description was wrong, so everything agreed with it. Now any change that crosses that boundary gets compared against the real thing on the other side. No exceptions for small ones, because this one was small.</p>
                        </div>
                    </article>
                    <article class="story">
                        <span class="e-no">02</span>
                        <div>
                            <h3>I shipped a feature that spends my money.</h3>
                            <p>Every screenshot scan is a paid call to a vision model. Each user gets a limited number of scans, which sounds like enough protection. It isn&rsquo;t. The thing I was actually afraid of was everyone at once: a bug or a bad actor running up the bill while I slept.</p>
                            <p>So there&rsquo;s a daily ceiling across all users, checked before anyone&rsquo;s scan is counted. Past it, the app says try again later, nobody loses a scan, and I get one alert. Maybe I&rsquo;m paranoid. But the worst day now has a price, and I know what it is.</p>
                        </div>
                    </article>
                    <article class="story">
                        <span class="e-no">03</span>
                        <div>
                            <h3>A deploy said it worked and changed nothing.</h3>
                            <p>The production database once recorded a change as applied when it had never actually run. Every deploy after that went green against a database that didn&rsquo;t match the code.</p>
                            <p>The tempting fix was to log in and patch it by hand. I didn&rsquo;t, because a fix nobody can replay isn&rsquo;t really a fix. I wrote a correction that checks what the database really looks like first and is safe to run twice.</p>
                        </div>
                    </article>
                </div>
            </section>

            <section class="case-section">
                <p class="micro">What is next</p>
                <h2 class="section-title">People who aren&rsquo;t me.</h2>
                <p>So far the app has one very demanding user. The App Store submission is the next step, and most of what remains is Apple&rsquo;s paperwork.</p>
                <p>After that comes the piece I care most about: the app writing the plan itself. Today I write the training plan and the software keeps me honest. I believe the better product is one that looks at your goal, your last session and how recovered you are, and tells you what to lift today.</p>
                <p>Half of that already exists. The server can turn a plan into concrete sets with a reason attached to each one, and it has a guard against doing too much too soon. The iPhone screens for it don&rsquo;t exist yet. That&rsquo;s the next build.</p>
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

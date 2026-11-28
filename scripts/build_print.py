"""Build projects/print/index.html and its photos.

The page shell (head, header, footer) is taken from index.html. Photos come
from the Print project's own folder next to this repo: the reference pairs my
friends shot, and my own photos rendered by Print. The published images are
committed, so the page rebuilds without the source folder present.

Usage:
    python3 scripts/build_print.py
"""
from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path
from typing import Tuple

from PIL import Image, ImageOps

SITE = Path(__file__).resolve().parent.parent
SRC = SITE.parent.parent / "Photo App"
OUT = SITE / "images" / "work" / "print"

HOME_DESCRIPTION = "Nick Chua. AI at Brex, Bay Area. Projects I have built and shipped, and the essays behind them."
PAGE_DESCRIPTION = "Print: a film look for iPhone photos, built because I am boycotting Rian Johnson."

# name -> source file under Photo App/refs (shot by friends)
REFS = {
    "ref-office-stock": "stock_office.heic",
    "ref-office-app": "chromagraph_office.heic",
    "ref-street-stock": "stock_street.heic",
    "ref-street-app": "chromagraph_street.heic",
    "ref-livingroom-app": "chromagraph_livingroom.heic",
}
# name -> row in refs/wb_experiments/v3_apple_v2_v3.jpg (columns: Apple, v2, v3)
SHEET_ROWS = {"window": 0, "hallway": 1, "dog": 2}
CELL: Tuple[int, int] = (600, 800)
ROW_PITCH, LABEL = 844, 44


def swap(text: str, old: str, new: str) -> str:
    """Replace ``old`` with ``new``, failing loudly if the homepage shell changed."""
    if old not in text:
        raise SystemExit(f"homepage shell changed: {old[:40]!r} not found")
    return text.replace(old, new)


def save(im: Image.Image, name: str, long_edge: int = 1000) -> None:
    """Write ``im`` as a webp no larger than ``long_edge``, without metadata."""
    im = im.convert("RGB")
    im.thumbnail((long_edge, long_edge))
    im.save(OUT / f"{name}.webp", "WEBP", quality=82, method=6)


def build_images() -> None:
    """Convert the reference photos and cut my before/after pairs from the sheet."""
    if not SRC.exists():
        print("Photo App folder not found; keeping the published images")
        return
    OUT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        for name, source in REFS.items():
            jpg = Path(tmp) / f"{name}.jpg"
            subprocess.run(
                ["sips", "-s", "format", "jpeg", str(SRC / "refs" / source), "--out", str(jpg)],
                check=True, capture_output=True,
            )
            save(ImageOps.exif_transpose(Image.open(jpg)), name)
    sheet = Image.open(SRC / "refs" / "wb_experiments" / "v3_apple_v2_v3.jpg")
    for name, row in SHEET_ROWS.items():
        top = row * ROW_PITCH + LABEL
        for label, col in (("iphone", 0), ("print", 2)):
            left = col * CELL[0]
            save(sheet.crop((left, top, left + CELL[0], top + CELL[1])), f"mine-{name}-{label}")


def ref(stock: str, app: str, title: str, caption: str) -> str:
    """One reference figure: the stock camera beside the app, or the app alone."""
    imgs = ""
    if stock:
        imgs += f'<img src="/images/work/print/{stock}.webp" alt="{title}, stock iPhone camera" width="750" height="1000" loading="lazy">'
    imgs += f'<img src="/images/work/print/{app}.webp" alt="{title}, shot with the app" loading="lazy">'
    cls = "ref-pair" if stock else "ref-pair ref-pair--one"
    return f'''                    <figure>
                        <div class="{cls}">{imgs}</div>
                        <figcaption><b>{title}</b>{caption}</figcaption>
                    </figure>'''


def compare(name: str, title: str, caption: str) -> str:
    """A before/after frame: iPhone on the left of the cut, Print on the right."""
    return f'''                    <figure class="compare" data-compare>
                        <div class="compare-frame">
                            <img src="/images/work/print/mine-{name}-print.webp" alt="{title}, rendered by Print" width="600" height="800" loading="lazy">
                            <img class="compare-top" src="/images/work/print/mine-{name}-iphone.webp" alt="{title}, stock iPhone rendering" width="600" height="800" loading="lazy">
                            <span class="compare-line"></span>
                            <span class="compare-tag compare-tag--l">iPhone</span><span class="compare-tag compare-tag--r">Print</span>
                            <input type="range" min="0" max="100" value="50" aria-label="{title}: move between the iPhone photo and Print">
                        </div>
                        <figcaption><b>{title}</b>{caption}</figcaption>
                    </figure>'''


def main() -> None:
    """Write the images and the page."""
    build_images()
    home = (SITE / "index.html").read_text()
    head = home[: home.index("<main>")]
    head = swap(head, "<title>Nick Chua</title>", "<title>Print &middot; Nick Chua</title>")
    head = swap(head, HOME_DESCRIPTION, PAGE_DESCRIPTION)
    foot = swap(home[home.index("</main>"):], '<script src="/js/proto-data.js"></script>\n    ', "")

    refs = "\n".join([
        ref("ref-office-stock", "ref-office-app", "An office", "Stock camera on the left, the app on the right."),
        ref("ref-street-stock", "ref-street-app", "A street", "Same order."),
        ref("", "ref-livingroom-app", "A living room", "The app only."),
    ])
    mine = "\n".join([
        compare("window", "My window", "Drag the line."),
        compare("hallway", "My hallway", "The first version came out lemon yellow."),
        compare("dog", "The dog", "Indoors, under warm light."),
    ])

    body = f'''<main>
        <div class="container container--wide">
            <header class="case-head">
                <p class="micro"><a href="/#work">&larr; Work</a></p>
                <h1>Print<span class="stop">.</span></h1>
                <p class="lede">A film look for iPhone photos. I built it because I really dislike Rian Johnson, and I&rsquo;m boycotting all of his work.</p>
            </header>
            <hr class="rule">

            <section class="case-section">
                <p class="micro">Why I built it</p>
                <h2 class="section-title">This is a boycott.</h2>
                <p>Rian Johnson directed Episode 8, which I believe was the turning point in ruining the Star Wars franchise that I grew up with. (I wrote about where that trilogy ended up in <a class="inline" href="/articles/end-of-skywalkers.html">The End of The Skywalkers</a>.)</p>
                <p>Since then I&rsquo;ve refused to 1) watch anything he&rsquo;s produced, Knives Out included, and 2) consume any content he&rsquo;s created. That includes the newest viral photo app, the one he publicized on X.</p>
                <p>So what I did was have my friends take photos with their purchased version of the app, and I attempted to distill it for my own use.</p>
            </section>

            <section class="case-section">
                <p class="micro">The reference photos</p>
                <h2 class="section-title">What my friends sent me.</h2>
                <p>They shot the same scene twice, once with the stock iPhone camera and once with the app. These are what I worked from.</p>
                <div class="refs">
{refs}
                </div>
            </section>

            <section class="case-section">
                <p class="micro">Mine</p>
                <h2 class="section-title">What I made.</h2>
                <p>These are my own photos. The left side of each is what the iPhone gives you, and the right side is Print. It runs entirely on the phone, with no server and no subscription.</p>
                <div class="compares">
{mine}
                </div>
            </section>

            <section class="case-section">
                <p class="micro">How it went</p>
                <h2 class="section-title">The results aren&rsquo;t perfect.</h2>
                <p>That part was actually illuminating. It&rsquo;s very hard to distill taste from the finished pictures.</p>
                <p>Honestly, I didn&rsquo;t spend much time on this project. But it was fun to vent my anger for a bit.</p>
            </section>

            <div class="case-next">
                <a class="text-link" href="/#work">Back to all work &rarr;</a>
            </div>
        </div>
    '''
    out = SITE / "projects" / "print" / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(head + body + foot)
    print(f"wrote {out.relative_to(SITE)}")


if __name__ == "__main__":
    main()

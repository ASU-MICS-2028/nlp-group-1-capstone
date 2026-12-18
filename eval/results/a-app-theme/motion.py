"""Open the theme preview twice in Chrome, once normally and once with reduced motion asked for.

For each mode it prints three computed styles: whether the drifting pages (.mp-drift) are shown, the seal's
animation (.mp-stamp) and the answer's ink-in animation (.st-key-answer). Under "reduce" all three should
be off. It waits for the "In short" heading and then 1.5 s more, so the motion has started.

Run, with preview.py already served on http://localhost:8599 (the address in the code):

    uv run python eval/results/a-app-theme/motion.py > eval/results/a-app-theme/motion.txt

Reads: the running preview page. Writes: one line per mode to stdout (saved as motion.txt).
Needs Playwright and a local Chrome.
"""
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    for mode in ["no-preference", "reduce"]:
        pg = b.new_page(reduced_motion=mode)
        pg.goto("http://localhost:8599"); pg.wait_for_selector("text=In short", timeout=60000); pg.wait_for_timeout(1500)
        r = pg.evaluate("""() => ({drift: getComputedStyle(document.querySelector('.mp-drift')).display,
            stamp: getComputedStyle(document.querySelector('.mp-stamp')).animationName,
            answer: getComputedStyle(document.querySelector('.st-key-answer')).animationName})""")
        print(mode, r); pg.close()
    b.close()

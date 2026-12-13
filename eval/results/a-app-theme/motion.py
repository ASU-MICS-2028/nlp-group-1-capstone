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

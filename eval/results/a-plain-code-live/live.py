import sys
from playwright.sync_api import sync_playwright
URL = "https://34-38-179-68.sslip.io"
with sync_playwright() as p:
    b = p.chromium.launch()
    for place, expect in (("I live in Tamale South", "Haruna Iddrisu"), ("Bawku Central", "Bawku Central")):
        pg = b.new_page(viewport={"width": 1280, "height": 1600})
        pg.goto(URL, timeout=90000)
        box = pg.get_by_role("textbox").first
        box.wait_for(timeout=90000)
        box.fill(place); box.press("Enter")
        try:
            pg.get_by_text(expect).first.wait_for(timeout=60000); ok = "found"
        except Exception as e:
            ok = "NOT FOUND"
        pg.wait_for_timeout(4000)
        errs = pg.locator("[data-testid='stException']").count()
        name = place.replace(" ", "-").lower()
        pg.screenshot(path=f"live-{name}.png")
        print(place, "->", expect, ok, "| exceptions on page:", errs)
    b.close()

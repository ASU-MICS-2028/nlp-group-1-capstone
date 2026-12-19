"""Ask the same typed questions, and one spoken one, on one live site, and save what came back (#151).

    uv run --with playwright python eval/results/a-coolify/compare.py <name> <url> [clip.wav] [voice]

With "voice" as the last word only the spoken question runs, added to the saved file. Writes site-<name>.json next to this file: for each question, the dates and speakers of the speeches shown, whether
the cited summary appeared, the errors on the page, and the seconds from pressing Enter (or asking for the transcript). Speech text is not saved
(CC BY-NC-ND). Each typed question costs one Claude answer and the stance calls, from that server's daily cap.
"""
import json
import re
import sys
import time
from pathlib import Path

from playwright.sync_api import expect as expect_value, sync_playwright

ASKS = [("Tamale South", "Haruna Iddrisu", "school feeding"), ("Bawku Central", "Bawku Central", "roads")]


def read_page(pg, start):
    """What the page shows once the sources line is up, as a dict; start is when the question was sent."""
    pg.get_by_text("What they said").first.wait_for(timeout=180_000)
    pg.get_by_text("Speeches 2005 to July 2024").first.wait_for(timeout=120_000)
    heads = pg.locator("[data-testid='stExpander'] summary").all_inner_texts()
    return {"seconds": round(time.time() - start, 1), "summary": pg.get_by_text("In short").count() > 0,
            "speeches": [m.group(0) for h in heads if (m := re.search(r"\d{4}-\d{2}-\d{2} · [^·\n]+", h))],
            "errors": pg.locator("[data-testid='stException']").count()}


def open_mp(browser, url, place, expect):
    """A new page with the place typed in and the MP card showing, and the seconds that took."""
    start = time.time()
    pg = browser.new_page(viewport={"width": 1280, "height": 1600})
    pg.goto(url, timeout=120_000)
    box = pg.get_by_role("textbox").first
    box.wait_for(timeout=180_000)
    box.fill(place)
    box.press("Enter")
    pg.get_by_text(expect).first.wait_for(timeout=120_000)
    pg.get_by_text("What do you want to know?").first.wait_for(timeout=60_000)
    return pg, round(time.time() - start, 1)


def main():
    """Run the typed questions, then the spoken one if a clip is given, and save the answers."""
    name, url, clip = sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None
    flags = ["--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream"]
    if clip:
        flags.append(f"--use-file-for-fake-audio-capture={Path(clip).resolve()}%noloop")
    saved = Path(__file__).with_name(f"site-{name}.json")
    only_voice = sys.argv[-1] == "voice"
    out = json.loads(saved.read_text()) if only_voice else {"url": url, "asked": []}
    with sync_playwright() as p:
        b = p.chromium.launch(args=flags)
        for place, expect, q in [] if only_voice else ASKS:
            pg, opened = open_mp(b, url, place, expect)
            box = pg.get_by_role("textbox").nth(1)
            box.fill(q)
            start = time.time()
            box.press("Enter")
            out["asked"].append({"place": place, "question": q, "open_seconds": opened, **read_page(pg, start)})
            print(out["asked"][-1], flush=True)
            pg.close()
        if clip:
            pg, _ = open_mp(b, url, *ASKS[0][:2])
            mic = pg.get_by_test_id("stAudioInput").get_by_role("button")
            mic.first.click()
            pg.wait_for_timeout(5000)
            pg.get_by_role("button", name="Stop recording").click()
            write = pg.get_by_role("button", name="Write down what I said")
            write.wait_for(timeout=60_000)
            start = time.time()
            write.click()
            box = pg.get_by_role("textbox").nth(1)
            expect_value(box).to_have_value(re.compile(r"\S"), timeout=120_000)
            heard = box.input_value()
            out["voice"] = {"heard": heard, "seconds": round(time.time() - start, 1)}
            print(out["voice"], flush=True)
        b.close()
    saved.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")


main()

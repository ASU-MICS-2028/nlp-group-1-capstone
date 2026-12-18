"""Step 4 of promise tracking (#25, decision 0010): what the news says about one pledge, checked live and saved.

    check(pledge, client) -> {"pledge_id", "checked_on", "summary", "items": [{status, what, url, date}]}

The first visitor to open a pledge pays for one Opus call with web search (about US$0.18, under the daily cap);
everyone after gets the saved result until it is 30 days old. An item whose link was not in the search results is
dropped, as cited answers drop a claim with no real source. Evidence only: never "kept" or "broken".
"""

import json
import sqlite3
from datetime import date
from pathlib import Path

from common.llm import MODEL, ROOT

DB = ROOT / "data" / "promise_checks.sqlite"
FRESH_DAYS = 30
SEARCH = {"type": "web_search_20250305", "name": "web_search", "max_uses": 3}  # the 20260318 version spent its
# searches inside code execution and returned nothing (eval/results/p-promises/run.md)
SYSTEM = (
    "You check what has happened since a Ghanaian Member of Parliament made a pledge in Parliament. Search Ghanaian "
    "news (myjoyonline.com, graphic.com.gh, citinewsroom.com, ghanaweb.com, gna.org.gh, modernghana.com) and official "
    "sites. Always search at least once before answering. Report only evidence you found, each item with the page's URL and date: status 'done', 'in_progress', "
    "'not_done' or 'unclear'. Beware of a different road, school or town with a similar name. Never judge whether the "
    "pledge was kept or broken; if you find nothing, return no items and say so. Plain English, under 120 words."
)
SCHEMA = {
    "type": "object",
    "properties": {"summary": {"type": "string"}, "items": {"type": "array", "items": {
        "type": "object", "properties": {"status": {"type": "string", "enum": ["done", "in_progress", "not_done", "unclear"]},
                                         "what": {"type": "string"}, "url": {"type": "string"}, "date": {"type": "string"}},
        "required": ["status", "what", "url", "date"], "additionalProperties": False}}},
    "required": ["summary", "items"],
    "additionalProperties": False,
}


def _db(path: Path) -> sqlite3.Connection:
    path.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(path)
    con.execute("CREATE TABLE IF NOT EXISTS checks (pledge_id TEXT PRIMARY KEY, checked_on TEXT, result TEXT)")
    return con


def saved(pledge_id: str, db: Path = DB) -> dict | None:
    row = _db(db).execute("SELECT result FROM checks WHERE pledge_id = ?", (pledge_id,)).fetchone()
    return json.loads(row[0]) if row else None


def _today() -> str:
    return date.today().isoformat()


def check(pledge: dict, client, db: Path = DB, today=_today) -> dict:
    old = saved(pledge["pledge_id"], db)
    if old and (date.fromisoformat(today()) - date.fromisoformat(old["checked_on"])).days < FRESH_DAYS:
        return old
    ask = (f"Pledge made in Parliament on {pledge['date']} by {pledge['speaker']}: {pledge['what']}. "
           f"Places: {pledge['place'] or 'not named'}. Their words: \"{pledge['sentence']}\"")
    r = client.messages.create(model=MODEL, max_tokens=3000, system=SYSTEM, tools=[SEARCH],
                               messages=[{"role": "user", "content": ask}],
                               output_config={"effort": "low", "format": {"type": "json_schema", "schema": SCHEMA}})
    if not any(b.type == "web_search_tool_result" for b in r.content):  # 3 of 20 in the p-news sample: not saved,
        return {"pledge_id": pledge["pledge_id"], "checked_on": today(), "items": [],  # so the next visit retries
                "summary": "The news search did not run this time; please try again."}
    found = set()  # every URL the search returned (a failed search's content is an error, not a list)
    for b in r.content:
        if b.type == "web_search_tool_result" and isinstance(b.content, list):
            for c in b.content:
                found.add(c.url)
    out = json.loads("".join(b.text for b in r.content if b.type == "text"))
    result = {"pledge_id": pledge["pledge_id"], "checked_on": today(), "summary": out["summary"],
              "items": [i for i in out["items"] if i["url"] in found]}
    with _db(db) as con:
        con.execute("INSERT OR REPLACE INTO checks VALUES (?, ?, ?)",
                    (pledge["pledge_id"], result["checked_on"], json.dumps(result)))
    return result

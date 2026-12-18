"""Audit the 50 zero-speech MP terms and ministerial speaker labels (#145, follow-up to #82).

    uv run python eval/results/f-fairness/zero_speech_audit.py > eval/results/f-fairness/zero_speech_audit.json

Reads common/mps.csv (with gender from gender.py) and data/utterances_*.csv (not in git).
Tests two questions left open in run.md:
1. How many unlinked utterances in the 8th and 9th Parliaments use ministerial/office titles?
2. For the MP terms with zero linked speeches, did they stay silent or did Hansard print their
   names in a form the linker did not match (married/hyphenated surname, spelling difference,
   word-order swap, extra middle name, or heading noise)?

Every matched speaker string is kept in the JSON output so a person can inspect every row.
"""

import csv
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TITLES = {
    "mr", "mrs", "ms", "miss", "madam", "dr", "prof", "hon", "rev",
    "alhaji", "hajia", "nana", "ing", "esq", "sir", "mp", "ndc", "npp", "ind",
}
CHAIR_OR_GROUP_WORDS = ("speaker", "chairman", "chairperson", "clerk", "members", "member", "leader", "other")


def norm(text: str) -> str:
    """Keep lowercase ASCII letters only."""
    return re.sub(r"[^a-z]", "", text.lower())


def words(text: str) -> list[str]:
    """Split text into lowercase alphabetic words, dropping common titles and party tags."""
    out = []
    for token in re.findall(r"[a-zA-Z]+", text.lower()):
        if token not in TITLES and len(token) >= 2:
            out.append(token)
    return out


def edit_distance_le_1(a: str, b: str) -> bool:
    """Return True when two strings differ by at most 1 insertion, deletion, or substitution."""
    if a == b:
        return True
    if abs(len(a) - len(b)) > 1:
        return False
    if len(a) == len(b):
        diffs = 0
        for ca, cb in zip(a, b):
            if ca != cb:
                diffs += 1
                if diffs > 1:
                    return False
        return True
    short, long = (a, b) if len(a) < len(b) else (b, a)
    i = 0
    j = 0
    skipped = False
    while i < len(short) and j < len(long):
        if short[i] == long[j]:
            i += 1
            j += 1
        elif not skipped:
            skipped = True
            j += 1
        else:
            return False
    return True


def has_bracketed_name(speaker_raw: str) -> bool:
    """Return True if speaker_raw has a parenthesised person name (not just '(MP)')."""
    for group in re.findall(r"\(([^)]*)\)", speaker_raw):
        cleaned = group.strip()
        if cleaned and cleaned.upper() != "MP" and "—" not in cleaned:
            return True
    return False


def load_mp_terms() -> list[dict]:
    """Load 8th and 9th Parliament MP rows from common/mps.csv."""
    rows = []
    with open(ROOT / "common" / "mps.csv", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            if row["parliament"] in ("8", "9"):
                row["end"] = row["end_date"] or "9999-12-31"
                rows.append(row)
    return rows


def scan_utterances(rows: list[dict]) -> tuple[dict, dict, list[dict]]:
    """Scan both utterance CSVs for linked counts, unlinked role stats, and unlinked speakers per term."""
    csv.field_size_limit(sys.maxsize)
    by_id = defaultdict(list)
    for row in rows:
        by_id[row["mp_id"]].append(row)
        row["speeches"] = 0

    unlinked_stats = {}
    unlinked_speakers = {"8": Counter(), "9": Counter()}
    for parl in ("8", "9"):
        unlinked_stats[parl] = {
            "total_utterances": 0,
            "linked_utterances": 0,
            "unlinked_utterances": 0,
            "minister_or_ag_total": 0,
            "minister_with_bracketed_name": 0,
            "minister_office_only": 0,
            "chair_or_group": 0,
            "other_named_unlinked": 0,
        }

    for fname in ("utterances_corpus.csv", "utterances_hansard.csv"):
        with open(ROOT / "data" / fname, encoding="utf-8", newline="") as f:
            for utt in csv.DictReader(f):
                day = utt["sitting_date"]
                if "2021-01-07" <= day <= "2025-01-06":
                    parl = "8"
                elif day >= "2025-01-07":
                    parl = "9"
                else:
                    continue
                stats = unlinked_stats[parl]
                stats["total_utterances"] += 1
                if utt["mp_id"]:
                    stats["linked_utterances"] += 1
                    for row in by_id.get(utt["mp_id"], []):
                        if row["start_date"] <= day <= row["end"]:
                            row["speeches"] += 1
                else:
                    stats["unlinked_utterances"] += 1
                    raw = utt["speaker_raw"].strip()
                    low = raw.lower()
                    unlinked_speakers[parl][raw] += 1
                    if "minister" in low or "attorney" in low:
                        stats["minister_or_ag_total"] += 1
                        if has_bracketed_name(raw):
                            stats["minister_with_bracketed_name"] += 1
                        else:
                            stats["minister_office_only"] += 1
                    elif any(word in low for word in CHAIR_OR_GROUP_WORDS):
                        stats["chair_or_group"] += 1
                    else:
                        stats["other_named_unlinked"] += 1

    zero_rows = [row for row in rows if row["speeches"] == 0]
    return unlinked_stats, unlinked_speakers, zero_rows


def build_unique_tokens(rows: list[dict]) -> set[tuple[str, str]]:
    """Return (parliament, token) pairs that appear in only one MP's name in that parliament."""
    counts = Counter()
    for row in rows:
        for tok in set(words(row["name"])):
            if len(tok) >= 4:
                counts[(row["parliament"], tok)] += 1
    unique = set()
    for pair, count in counts.items():
        if count == 1:
            unique.add(pair)
    return unique


def match_speaker_to_zero_mp(
    speaker_raw: str,
    mp: dict,
    unique_tokens: set[tuple[str, str]],
) -> str | None:
    """Return the mismatch category if speaker_raw reliably identifies this zero-speech MP, else None.

    Uses strict rules so shared words like 'abdul' or 'mahama' do not match other MPs.
    """
    parl = mp["parliament"]
    mp_words = words(mp["name"])
    mp_word_set = set(mp_words)
    raw_words = words(speaker_raw)
    raw_word_set = set(raw_words)
    if not raw_words:
        return None

    # 1. Exact hyphenated-name drop (one part present, other part missing: e.g. "Cudjoe-Ghansah" -> "Cudjoe", "Affo-Toffey" -> "Toffey")
    raw_parts = mp["name"].split()
    dropped_hyphen_part = False
    for part in raw_parts:
        if "-" in part:
            subs = [norm(sub) for sub in part.split("-") if len(norm(sub)) >= 4]
            present = [sub for sub in subs if sub in raw_word_set]
            missing = [sub for sub in subs if sub not in raw_word_set]
            if present and missing:
                dropped_hyphen_part = True
                if any((parl, sub) in unique_tokens and len(sub) >= 5 for sub in present):
                    return "married_or_hyphen_surname"

    # Married hyphenation added in Hansard (e.g. "Ursula G Owusu" -> "Mrs Ursula Owusu-Ekuful")
    first_tok = mp_words[0]
    last_tok = mp_words[-1]
    if len(first_tok) >= 5 and (parl, first_tok) in unique_tokens and first_tok in raw_word_set and last_tok in raw_word_set:
        if re.search(rf"\b{re.escape(last_tok)}-[a-z]+", speaker_raw.lower()):
            return "married_or_hyphen_surname"

    # 2. Explicit constituency tag in Hansard heading, e.g. "(NDC — North Dayi)"
    seat_clean = re.sub(r"\(.*?\)", "", mp["constituency"]).strip().lower()
    if seat_clean and len(seat_clean) >= 4 and seat_clean in speaker_raw.lower():
        if any(w in raw_word_set for w in mp_word_set):
            if mp_words[-1] not in raw_word_set:
                if any(edit_distance_le_1(mp_words[-1], rw) and len(mp_words[-1]) >= 5 for rw in raw_words):
                    return "spelling_difference"
                if "mrs" in speaker_raw.lower():
                    return "married_or_hyphen_surname"
                if any(rw.startswith(mp_words[-1][:3]) for rw in raw_words):
                    return "spelling_difference"
                return "word_order_or_extra_name"
            if re.match(r"^(Q\.\s*\d+|The\s+)", speaker_raw):
                return "heading_parse_noise"
            return "word_order_or_extra_name"

    # 3. Spelling difference on the MP's surname (or unique first/last token len >= 7)
    exact_overlap = mp_word_set & raw_word_set
    surname_candidates = [w for w in (mp_words[-1], mp_words[0]) if len(w) >= 5]
    near_matches = []
    for mw in surname_candidates:
        if mw in raw_word_set:
            continue
        for rw in raw_words:
            if len(rw) >= 4 and edit_distance_le_1(mw, rw):
                near_matches.append((mw, rw))
                break
    if near_matches:
        if exact_overlap or any((parl, mw) in unique_tokens and len(mw) >= 7 for mw, _ in near_matches):
            return "spelling_difference"

    # 4. Two or more exact name tokens from the MP (at least one unique, or >= 3 tokens) -> word order / extra middle name / noise
    if len(exact_overlap) >= 2:
        has_unique = any((parl, tok) in unique_tokens for tok in exact_overlap)
        if has_unique or len(exact_overlap) >= 3:
            if re.match(r"^(Q\.\s*\d+|The\s+)", speaker_raw):
                return "heading_parse_noise"
            if dropped_hyphen_part:
                return "married_or_hyphen_surname"
            return "word_order_or_extra_name"

    return None


def main() -> None:
    """Run the zero-speech and ministerial-title audit and print JSON to stdout."""
    rows = load_mp_terms()
    unlinked_stats, unlinked_speakers, zero_rows = scan_utterances(rows)
    unique_tokens = build_unique_tokens(rows)

    per_mp = []
    reason_counts = Counter()
    reason_by_gender = defaultdict(Counter)
    recovered_speeches_by_gender = Counter()

    # Also detect married-surname-only forms like "Mrs Owusu-Ekuful" once we find a full match ("Mrs Ursula Owusu-Ekuful")
    for mp in sorted(zero_rows, key=lambda r: (r["parliament"], r["name"])):
        parl = mp["parliament"]
        matched_speakers = []
        reason_votes = Counter()
        married_hyphen_surnames = set()

        # Pass 1: find all directly matched speaker strings
        for raw, count in unlinked_speakers[parl].items():
            reason = match_speaker_to_zero_mp(raw, mp, unique_tokens)
            if reason:
                matched_speakers.append((raw, count, reason))
                reason_votes[reason] += count
                if reason == "married_or_hyphen_surname":
                    last_tok = words(mp["name"])[-1]
                    for m in re.findall(rf"\b({re.escape(last_tok)}-[a-z]+)\b", raw.lower()):
                        married_hyphen_surnames.add(m)

        # Pass 2: if a married hyphenated surname was confirmed (e.g. "owusu-ekuful"), also count bare "Mrs Owusu-Ekuful"
        if married_hyphen_surnames:
            already = {raw for raw, _, _ in matched_speakers}
            for raw, count in unlinked_speakers[parl].items():
                if raw in already:
                    continue
                low = raw.lower()
                if any(ms in low for ms in married_hyphen_surnames):
                    matched_speakers.append((raw, count, "married_or_hyphen_surname"))
                    reason_votes["married_or_hyphen_surname"] += count

        matched_speakers.sort(key=lambda item: (-item[1], item[0]))
        total_found = sum(count for _, count, _ in matched_speakers)
        if reason_votes:
            primary_reason = reason_votes.most_common(1)[0][0]
        else:
            primary_reason = "no_unlinked_match_found"

        gender = mp.get("gender") or "unknown"
        reason_counts[primary_reason] += 1
        reason_by_gender[gender][primary_reason] += 1
        recovered_speeches_by_gender[gender] += total_found

        per_mp.append({
            "mp_id": mp["mp_id"],
            "name": mp["name"],
            "parliament": parl,
            "party": mp["party"],
            "constituency": mp["constituency"],
            "gender": gender,
            "primary_reason": primary_reason,
            "unlinked_speeches_found": total_found,
            "top_speaker_strings": [[raw, count] for raw, count, _ in matched_speakers[:5]],
        })

    output = {
        "unlinked_role_breakdown": unlinked_stats,
        "zero_speech_total": len(zero_rows),
        "zero_speech_with_unlinked_match": sum(1 for row in per_mp if row["unlinked_speeches_found"] > 0),
        "zero_speech_total_recovered_speeches": sum(row["unlinked_speeches_found"] for row in per_mp),
        "by_reason": dict(sorted(reason_counts.items())),
        "by_gender_and_reason": {g: dict(sorted(c.items())) for g, c in sorted(reason_by_gender.items())},
        "recovered_speeches_by_gender": dict(sorted(recovered_speeches_by_gender.items())),
        "per_zero_speech_mp": per_mp,
    }
    print(json.dumps(output, indent=1))


if __name__ == "__main__":
    main()

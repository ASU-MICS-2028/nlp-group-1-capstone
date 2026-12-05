"""Link a Hansard speaker string ("Dr A. A. Osei") to one MP, or to nobody (decision 0003).

A wrong MP is worse than `unknown`, so a name only links when exactly one MP sitting on that date fits it:
- the surnames match, and every other word is one of the MP's given names, or its initial, in order;
- several MPs fit ("Mr Iddrisu"): link only if exactly one of them was named in full at the same sitting.
"""

import re
import unicodedata

from common.contracts import MP

TITLES = {
    "mr", "mrs", "ms", "miss", "dr", "prof", "hon", "rev", "alhaji", "hajia", "nana", "ing", "esq", "sir",
    "maj", "capt", "lt", "gen", "col", "brig", "cdr", "rtd", "retd", "emeritus", "mp",
}
# A speaker containing any of these is not one MP speaking for themselves (the chair, a group, a role with no name).
NOT_A_MEMBER = {"speaker", "members", "member", "other", "chairman", "chairperson", "clerk", "deputy", "minister", "leader"}


def key(word: str) -> str:
    return re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFKD", word).encode("ascii", "ignore").decode().lower())


def speaker_tokens(raw: str) -> list[str]:
    """Name words without titles or bracketed honorifics; [] if the speaker is not a single named member."""
    s = re.sub(r"\([^)]*\)?", " ", raw).replace(")", " ").replace(".", ". ")  # "(retd" is often left unclosed
    words = [w.strip(".,;:") for w in s.split()]
    words = [w for w in words if w]
    if any(w.lower() in NOT_A_MEMBER for w in words):
        return []
    return [w for w in words if w.lower() not in TITLES]


def _words(mp_name: str) -> list[str]:
    return re.sub(r"\s*-\s*", "-", mp_name).split()  # "Anyimadu - Antwi" -> "Anyimadu-Antwi"


def _given_fit(words: list[str], given: list[str]) -> bool:
    """Every word is a later given name, or its initial, in order."""
    i = 0
    for t in words:
        k = key(t)
        while i < len(given) and not (key(given[i]) == k or (len(k) == 1 and key(given[i]).startswith(k))):
            i += 1
        if i == len(given):
            return False
        i += 1
    return True


def _surname_splits(mp_name: str) -> list[tuple[list[str], str]]:
    """(given names, surname key) for each way to read the name; 'Osei Kyei Mensah Bonsu' can end in 'Kyei-Mensah-Bonsu'."""
    w = _words(mp_name)
    return [(w[:-k], key("".join(w[-k:]))) for k in range(1, len(w))] or [([], key(w[0]))]


def name_matches(tokens: list[str], mp_name: str) -> bool:
    return bool(tokens) and any(key(tokens[-1]) == sk and _given_fit(tokens[:-1], g) for g, sk in _surname_splits(mp_name))


def surname_first_matches(tokens: list[str], mp_name: str) -> bool:
    """Some Wikipedia rows put the surname first ('Muntaka Mohammed Mubarak'). Used only when nothing else fits.
    ponytail: first word only, not any word, to keep wrong links rare."""
    w = _words(mp_name)
    return bool(tokens) and len(w) > 1 and key(tokens[-1]) == key(w[0]) and _given_fit(tokens[:-1], w[1:])


def _is_exact(tokens: list[str], mp_name: str) -> bool:
    return all(len(key(t)) > 1 for t in tokens) and key("".join(tokens)) == key("".join(_words(mp_name)))


class Linker:
    def __init__(self, mps: list[MP]):
        self.by_surname: dict[str, list[MP]] = {}
        self.by_first: dict[str, list[MP]] = {}
        self.by_middle: dict[str, list[MP]] = {}
        for m in mps:
            for w in _words(m.name)[1:-1]:
                self.by_middle.setdefault(key(w), []).append(m)
            for sk in {sk for _, sk in _surname_splits(m.name)}:
                self.by_surname.setdefault(sk, []).append(m)
            self.by_first.setdefault(key(_words(m.name)[0]), []).append(m)

    def candidates(self, tokens: list[str], day: str) -> dict[str, MP]:
        if not tokens:
            return {}
        sitting = lambda m: m.start_date <= day <= (m.end_date or "9999")
        k = key(tokens[-1])
        found = {m.mp_id: m for m in self.by_surname.get(k, []) if sitting(m) and name_matches(tokens, m.name)}
        if not found and not any(sitting(m) for m in self.by_middle.get(k, [])):
            # the fallback is only safe when no sitting MP has this word mid-name ("Samuel George Nartey")
            found = {m.mp_id: m for m in self.by_first.get(k, []) if sitting(m) and surname_first_matches(tokens, m.name)}
        return found

    def link_sitting(self, day: str, speakers: list[str]) -> list[tuple[str | None, str]]:
        """(mp_id, link_method) for each speaker of one sitting, in order."""
        cache = {}
        for s in speakers:
            if s not in cache:
                tokens = speaker_tokens(s)
                cache[s] = (tokens, self.candidates(tokens, day))
        named = {next(iter(c)) for _, c in cache.values() if len(c) == 1}  # MPs this sitting names unambiguously
        out = []
        for s in speakers:
            tokens, cands = cache[s]
            if len(cands) == 1:
                mp = next(iter(cands.values()))
                out.append((mp.mp_id, "exact" if _is_exact(tokens, mp.name) else "parliament_list"))
                continue
            seen = [i for i in cands if i in named]
            out.append((seen[0], "same_day") if len(seen) == 1 else (None, "unknown"))
        return out

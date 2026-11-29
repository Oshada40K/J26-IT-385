"""Build onet_titles.json: O*NET 30.0 occupation titles and alternate titles for career evidence.

    cd backend && python -m app.component01_skill.data.build_onet_titles

Keeps an alternate title only when it is specific: it must belong to at most MAX_CODES occupations
and must not be a single generic word ("Consultant", "Officer", "Registrar"...). Titles are stored
already normalised (see career_evidence.normalise) so matching is a dictionary lookup.
Source: O*NET 30.0 Database, U.S. Department of Labor/ETA, CC BY 4.0.
"""
import csv
import io
import json
from collections import defaultdict
from pathlib import Path

import httpx

from ..services.career_evidence import GENERIC_WORDS, normalise, occupational_word

BASE = "https://www.onetcenter.org/dl_files/database/db_30_0_text/"
OUT = Path(__file__).with_name("onet_titles.json")
MAX_CODES = 2


def rows(name):
    response = httpx.get(BASE + name, timeout=90, follow_redirects=True)
    response.raise_for_status()
    return list(csv.DictReader(io.StringIO(response.text), delimiter="\t"))


def main():
    titles = {r["O*NET-SOC Code"]: r["Title"] for r in rows("Occupation Data.txt")}
    phrase_codes = defaultdict(set)
    for code, title in titles.items():
        phrase_codes[normalise(title)].add(code)
    for r in rows("Alternate Titles.txt"):
        for value in (r["Alternate Title"], r.get("Short Title") or ""):
            if value.strip():
                phrase_codes[normalise(value)].add(r["O*NET-SOC Code"])
    phrases = {}
    for phrase, codes in phrase_codes.items():
        words = phrase.split()
        if not words or len(codes) > MAX_CODES or len(phrase) < 4:
            continue
        if len(words) == 1 and not occupational_word(words[0]):
            continue
        if all(w in GENERIC_WORDS for w in words):
            continue
        phrases[phrase] = sorted(codes)
    OUT.write_text(json.dumps({"onet_version": "30.0", "license": "O*NET 30.0 Database, U.S. DOL/ETA, CC BY 4.0",
                               "titles": titles, "phrases": phrases}, separators=(",", ":")), encoding="utf-8")
    print(f"{len(titles)} occupations, {len(phrases)} title phrases -> {OUT.name}")


if __name__ == "__main__":
    main()

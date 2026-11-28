"""Build onet_extra.json (O*NET 30.0 interests + knowledge) for the eligible occupations.

    cd backend && python -m app.component03_career.onet_extra.build

Downloads Interests.txt and Knowledge.txt from onetcenter.org (CC BY 4.0, same release as the
matcher's catalogue), keeps only what Component 03 uses and writes a compact JSON:
  - interests: RIASEC occupational-interest scores (scale OI, 1-7) per occupation
  - knowledge: importance (scale IM, 1-5) of each of the 33 knowledge areas per occupation
The raw files are not kept.
"""
import csv
import io
import json
from pathlib import Path

import httpx

BASE = "https://www.onetcenter.org/dl_files/database/db_30_0_text/"
HERE = Path(__file__).parent
CATALOGUE = HERE.parent / "job_matching_training_output" / "preprocessing_catalogue.json"
RIASEC = ["Realistic", "Investigative", "Artistic", "Social", "Enterprising", "Conventional"]


def rows(name):
    response = httpx.get(BASE + name, timeout=60, follow_redirects=True)
    response.raise_for_status()
    return list(csv.DictReader(io.StringIO(response.text), delimiter="\t"))


def main():
    codes = {job["code"] for job in json.loads(CATALOGUE.read_text(encoding="utf-8"))["jobs"]}
    interests, knowledge, areas = {}, {}, []
    for row in rows("Interests.txt"):
        if row["O*NET-SOC Code"] in codes and row["Scale ID"] == "OI" and row["Element Name"] in RIASEC:
            interests.setdefault(row["O*NET-SOC Code"], {})[row["Element Name"]] = float(row["Data Value"])
    for row in rows("Knowledge.txt"):
        if row["O*NET-SOC Code"] in codes and row["Scale ID"] == "IM":
            if row["Element Name"] not in areas:
                areas.append(row["Element Name"])
            knowledge.setdefault(row["O*NET-SOC Code"], {})[row["Element Name"]] = float(row["Data Value"])
    out = {
        "onet_version": "30.0", "license": "O*NET 30.0 Database, U.S. Department of Labor/ETA, CC BY 4.0",
        "riasec": RIASEC, "knowledge_areas": areas,
        "interests": {c: [v[name] for name in RIASEC] for c, v in interests.items() if len(v) == 6},
        "knowledge": {c: [v.get(a, 1.0) for a in areas] for c, v in knowledge.items()},
    }
    (HERE / "onet_extra.json").write_text(json.dumps(out, separators=(",", ":")), encoding="utf-8")
    print(f"{len(out['interests'])} occupations with interests, {len(out['knowledge'])} with knowledge, {len(areas)} areas")


if __name__ == "__main__":
    main()

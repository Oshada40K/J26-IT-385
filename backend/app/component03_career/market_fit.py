"""Fit vs market demand: the model's fit for each recommended career next to live job-board demand.

Two separate, clearly labelled dimensions, never merged into one score:
  - FIT: the prototype XGBoost match score (how well the candidate's skills fit the career).
  - DEMAND: open listings, new postings, demand rank and disclosed salaries for the matching
    career family in the Market Pulse data (Sri Lanka, remote, global), read-only.

O*NET occupations are linked to Market Pulse career families by the hand-checked CROSSWALK
below (not by title regexes, which mis-map titles such as "Credit Analysts"). Careers outside
the crosswalk have no tracked market data and are reported as such; nothing is estimated.
"""
from . import exchange_rate
from ..market_pulse import config as market_config
from ..market_pulse import service as market

MARKETS = ["sri_lanka", "remote", "global"]

# O*NET 30.0 title -> Market Pulse career family.
CROSSWALK = {
    "Software Developers": "Software Engineer",
    "Computer Programmers": "Software Engineer",
    "Software Quality Assurance Analysts and Testers": "QA / Test Engineer",
    "Web Developers": "Frontend Developer",
    "Video Game Designers": "Game Developer",
    "Information Security Analysts": "Cybersecurity Specialist",
    "Information Security Engineers": "Cybersecurity Specialist",
    "Database Administrators": "Database Administrator",
    "Database Architects": "Database Administrator",
    "Data Warehousing Specialists": "Data Engineer",
    "Business Intelligence Analysts": "Data Analyst",
    "Computer Systems Analysts": "Business / Systems Analyst",
    "Computer Network Architects": "Systems / Network Administrator",
    "Network and Computer Systems Administrators": "Systems / Network Administrator",
    "Web Administrators": "Systems / Network Administrator",
    "Computer Network Support Specialists": "IT Support Specialist",
    "Computer User Support Specialists": "IT Support Specialist",
    "Computer Systems Engineers/Architects": "Solutions / Software Architect",
    "Information Technology Project Managers": "IT Project Manager",
    "Computer and Information Systems Managers": "Engineering Manager",
    "Computer Hardware Engineers": "Embedded Systems Engineer",
    "Technical Writers": "Technical Writer",
}
LEVELS = [(1 / 3, "high"), (2 / 3, "medium"), (1.01, "low")]


def _demand_level(rank, tracked):
    if not rank or not tracked:
        return "none"
    return next(label for limit, label in LEVELS if rank / tracked <= limit)


def _market_block(market_key):
    trending = market.trending(market_key, limit=50)
    if trending.get("status") != "ready":
        return {"status": trending.get("status", "unavailable"), "careers": {}, "salaries": {}, "tracked": 0}
    salary = market.salary_insights(market_key)
    salaries = {row["career"]: {"median": row["median"], "p25": row["p25"], "p75": row["p75"], "sample_size": row["sample_size"]}
                for row in salary.get("careers", [])}
    salaries.update({row["career"]: {"median": None, "p25": None, "p75": None, "sample_size": row["sample_size"]}
                     for row in salary.get("insufficient", [])})
    return {"status": "ready", "snapshot_date": trending.get("snapshot_date"), "last_updated": trending.get("last_updated"),
            "careers": {row["career"]: row for row in trending.get("careers", [])}, "salaries": salaries,
            "tracked": trending.get("tracked_careers", 0), "min_salary_sample": salary.get("min_sample")}


def compute_market_fit(jobs):
    """`jobs`: [{ranking, job, score}] from the recommendation. Returns fit and demand side by side."""
    blocks = {key: _market_block(key) for key in MARKETS}
    rows = []
    for job in jobs:
        family = CROSSWALK.get(job["job"])
        demand = {}
        for key, block in blocks.items():
            if not family or block["status"] != "ready":
                demand[key] = None
                continue
            row = block["careers"].get(family)
            demand[key] = {
                "active_listings": row["active_listings"] if row else 0,
                "share_pct": row["share_pct"] if row else 0.0,
                "demand_rank": row["rank"] if row else None,
                "tracked_careers": block["tracked"],
                "demand_level": _demand_level(row["rank"] if row else None, block["tracked"]),
                "new_postings_7d": row["new_postings"] if row else 0,
                "growth": row["growth"] if row else None,
                "salary": block["salaries"].get(family),
            }
        rows.append({"ranking": job["ranking"], "job": job["job"], "fit_score": job["score"],
                     "market_career": family, "demand": demand})
    return {
        "markets": [{"market": key, "label": market_config.MARKETS[key]["label"], "status": block["status"],
                     "snapshot_date": block.get("snapshot_date"), "last_updated": block.get("last_updated"),
                     "tracked_careers": block["tracked"]} for key, block in blocks.items()],
        "jobs": rows,
        "min_salary_sample": next((b.get("min_salary_sample") for b in blocks.values() if b.get("min_salary_sample")), None),
        "salary_basis": "Yearly USD pay as disclosed in listings (monthly x12); a median needs a minimum sample.",
        # Current USD->LKR rate for showing salaries in rupees; None means show USD only.
        "exchange_rate": exchange_rate.usd_to_lkr(),
        "meaning": ("Fit is the prototype model's skill-match score. Demand is counted from public job-board listings "
                    "(Market Pulse) for the matching career family, not the whole labour market. They are shown side by "
                    "side and never combined. Careers outside the tracked tech families have no market data."),
    }

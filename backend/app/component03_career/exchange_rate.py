"""Current USD -> LKR exchange rate for showing job-board salaries in Sri Lankan rupees.

Source: ExchangeRate-API's free open endpoint (no key, updated daily). The rate is cached in
memory for CACHE_SECONDS. If it cannot be fetched, `usd_to_lkr()` returns None and the UI
shows USD only; a rate is never guessed or hard-coded. Nothing about the user is sent.
"""
import time
from email.utils import parsedate_to_datetime
from threading import Lock

import httpx

URL = "https://open.er-api.com/v6/latest/USD"
SOURCE = "ExchangeRate-API (open.er-api.com)"
CACHE_SECONDS = 6 * 3600
RETRY_SECONDS = 300          # after a failure, wait before trying again
TIMEOUT_SECONDS = 6

_lock = Lock()
_cache = {"value": None, "fetched": 0.0, "failed": 0.0}


def _fetch():
    response = httpx.get(URL, timeout=TIMEOUT_SECONDS, headers={"User-Agent": "careernova-career-api"})
    response.raise_for_status()
    data = response.json()
    rate = float(data["rates"]["LKR"])
    if data.get("result") != "success" or not 50 < rate < 5000:      # sanity bounds on the reply
        raise ValueError("Unexpected exchange-rate response")
    updated = data.get("time_last_update_utc")
    as_of = parsedate_to_datetime(updated).date().isoformat() if updated else None
    return {"usd_to_lkr": round(rate, 4), "as_of": as_of, "source": SOURCE, "source_url": "https://www.exchangerate-api.com"}


def usd_to_lkr():
    """{"usd_to_lkr", "as_of", "source", "source_url"} or None when no current rate is available."""
    now = time.time()
    with _lock:
        if _cache["value"] and now - _cache["fetched"] < CACHE_SECONDS:
            return _cache["value"]
        if now - _cache["failed"] < RETRY_SECONDS:
            return _cache["value"]          # recent failure: keep the last good rate (or None)
        try:
            _cache.update(value=_fetch(), fetched=now)
        except Exception:                    # network, HTTP or format problem: show USD only
            _cache["failed"] = now
        return _cache["value"]

#!/usr/bin/env python3
"""Check that Todd Renard's live tools are up. Stdlib only. No secrets.

A failed scheduled run of the Uptime check workflow is what sends GitHub's
standard workflow-failure email. This script does not send mail itself.
"""
from __future__ import annotations

import json
import os
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from typing import Callable

RATE_FEED_URL = "https://nardthefox.github.io/rate-tracker/data/all.json"
RENTAL_URL = "https://nardthefox.github.io/harbor-rental-public/"
WORKER_URL = "https://wix-fub-relay.toddsrenard.workers.dev"
RENTAL_MARKERS = (
    "Rental Calculator | Todd Renard",
    "Harbor Realty and Management Group",
)
# generated_at is rewritten on every successful weekday publish. The updater
# does not run on Saturday or Sunday, and GitHub often starts those weekday
# jobs hours late. The longest published gap in this repo's snapshot history
# is about 73 hours (Friday evening to Monday night). Four days covers that
# weekend gap, a late Monday run, and US holidays that land on a weekday
# without treating a weekly PMMS as-of date as a stale feed.
STALE_AFTER_SECONDS = 4 * 24 * 60 * 60
ATTEMPTS = 3
RETRY_DELAY_SECONDS = 15
TIMEOUT_SECONDS = 25
UA = "rate-tracker-uptime-check/1.0 (+https://github.com/nardthefox/rate-tracker)"
MAX_BODY = 2_000_000


def fetch(url: str) -> tuple[int | None, bytes, str | None]:
    request = urllib.request.Request(url, method="GET", headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
            return response.status, response.read(MAX_BODY), None
    except urllib.error.HTTPError as error:
        body = error.read(MAX_BODY) if error.fp else b""
        return error.code, body, None
    except Exception as error:  # DNS, timeout, TLS, connection reset
        return None, b"", f"{type(error).__name__}: {error}"


def with_retries(label: str, check: Callable[[], tuple[bool, str]]) -> tuple[bool, str]:
    last_detail = "no attempt ran"
    for attempt in range(1, ATTEMPTS + 1):
        ok, detail = check()
        last_detail = detail
        if ok:
            if attempt > 1:
                return True, f"{detail} (succeeded on attempt {attempt} of {ATTEMPTS})"
            return True, detail
        print(f"{label}: attempt {attempt} of {ATTEMPTS} failed: {detail}", flush=True)
        if attempt < ATTEMPTS:
            time.sleep(RETRY_DELAY_SECONDS)
    return False, f"{last_detail} (failed {ATTEMPTS} attempts)"


def snippet(body: bytes, limit: int = 180) -> str:
    text = body.decode("utf-8", errors="replace").replace("\n", " ").strip()
    if len(text) > limit:
        return text[:limit] + "…"
    return text or "(empty body)"


def check_rate_feed() -> tuple[bool, str]:
    status, body, error = fetch(RATE_FEED_URL)
    if error:
        return False, f"network error: {error}"
    if status != 200:
        return False, f"HTTP {status}; body: {snippet(body)}"
    try:
        payload = json.loads(body.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as parse_error:
        return False, f"HTTP 200 but the body is not valid JSON ({parse_error})"
    if not isinstance(payload, dict):
        return False, "HTTP 200 and JSON, but the top level is not an object"
    generated_at = payload.get("generated_at")
    if not isinstance(generated_at, str) or not generated_at:
        return False, "HTTP 200 and valid JSON, but generated_at is missing"
    try:
        generated = datetime.fromisoformat(generated_at)
    except ValueError:
        return False, f"HTTP 200 and valid JSON, but generated_at is not a date: {generated_at!r}"
    if generated.tzinfo is None:
        generated = generated.replace(tzinfo=timezone.utc)
    age_seconds = (datetime.now(timezone.utc) - generated.astimezone(timezone.utc)).total_seconds()
    age_hours = age_seconds / 3600
    if age_seconds > STALE_AFTER_SECONDS:
        return False, (
            f"HTTP 200 and valid JSON, but generated_at {generated_at} is "
            f"{age_hours:.1f} hours old (stale after 96 hours / 4 days)"
        )
    series = payload.get("series")
    if not isinstance(series, dict) or not series:
        return False, "HTTP 200 and valid JSON, but series is missing or empty"
    return True, (
        f"HTTP 200, valid JSON, generated_at {generated_at} "
        f"({age_hours:.1f} hours old)"
    )


def check_rental() -> tuple[bool, str]:
    status, body, error = fetch(RENTAL_URL)
    if error:
        return False, f"network error: {error}"
    if status != 200:
        return False, f"HTTP {status}; body: {snippet(body)}"
    html = body.decode("utf-8", errors="replace")
    missing = [marker for marker in RENTAL_MARKERS if marker not in html]
    if missing:
        return False, (
            "HTTP 200, but the page is missing expected text: "
            + ", ".join(repr(item) for item in missing)
        )
    return True, "HTTP 200 and the page contains the expected calculator title and brokerage name"


def check_worker() -> tuple[bool, str]:
    status, body, error = fetch(WORKER_URL)
    if error:
        return False, f"network error: {error}"
    if status is None:
        return False, "no HTTP status"
    if status >= 500:
        return False, f"HTTP {status}; body: {snippet(body)}"
    return True, f"HTTP {status} (any non-5xx response counts as up; GET is expected to return 405)"


CHECKS = (
    ("Rate tracker data feed", RATE_FEED_URL, check_rate_feed),
    ("Rental Calculator", RENTAL_URL, check_rental),
    ("Cloudflare Worker", WORKER_URL, check_worker),
)


def write_summary(lines: list[str]) -> None:
    path = os.environ.get("GITHUB_STEP_SUMMARY")
    text = "\n".join(lines) + "\n"
    print(text, end="")
    if path:
        with open(path, "a", encoding="utf-8") as handle:
            handle.write(text)


def main() -> int:
    results: list[tuple[str, str, bool, str]] = []
    for name, url, check in CHECKS:
        ok, detail = with_retries(name, check)
        results.append((name, url, ok, detail))

    down = [item for item in results if not item[2]]
    lines = ["# Uptime check", ""]
    if down:
        lines.append("One or more live tools look down.")
    else:
        lines.append("All checked tools look up.")
    lines.append("")
    for name, url, ok, detail in results:
        state = "Up" if ok else "DOWN"
        lines.append(f"- **{state}**: {name} ({url}) — {detail}")
    if down:
        lines.extend(
            [
                "",
                "## What is down",
                "",
            ]
        )
        for name, url, _ok, detail in down:
            lines.append(f"- {name} at {url} is down. Response: {detail}")
        lines.extend(
            [
                "",
                "This failed run is the signal. GitHub emails the workflow on failure; no other notification is sent.",
            ]
        )
    write_summary(lines)
    return 1 if down else 0


if __name__ == "__main__":
    sys.exit(main())

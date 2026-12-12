#!/usr/bin/env python3
"""Re-check every GitHub repo in an awesome list.

Reads the repo links between the list markers in README.md, asks the GitHub
REST API about each one, and flags repos that are missing, archived, renamed
(moved) or stale (no push for a while). Exits 1 if anything is flagged, so it
works as a CI step.

Standard library only. Set GITHUB_TOKEN to raise the rate limit from 60 to
5,000 requests an hour. The script only reads; it never writes to GitHub.

    python check_links.py                       # check README.md
    python check_links.py --since 2026-01-01    # stale = no push this year
    python check_links.py --repo owner/name     # check one repo
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

API = "https://api.github.com/repos/"
START, END = "<!-- list:start -->", "<!-- list:end -->"
REPO_URL = re.compile(r"https://github\.com/([A-Za-z0-9-]+)/([A-Za-z0-9._-]+)")
DEFAULT_MAX_AGE_DAYS = 180


class RateLimited(Exception):
    """GitHub refused the request because the rate limit is used up."""


def parse_repos(text: str) -> list[str]:
    """Return unique owner/name pairs linked in the list section, in order."""
    if START in text and END in text:
        text = text.split(START, 1)[1].split(END, 1)[0]
    repos: list[str] = []
    seen: set[str] = set()
    for owner, name in REPO_URL.findall(text):
        name = name.rstrip(".")
        if name.endswith(".git"):
            name = name[:-4]
        full = f"{owner}/{name}"
        if name and full.lower() not in seen:
            seen.add(full.lower())
            repos.append(full)
    return repos


def fetch_repo(full_name: str, token: str | None = None, timeout: float = 20) -> dict:
    """GET /repos/{owner}/{name}. Renamed repos redirect, and urllib follows."""
    req = urllib.request.Request(
        API + full_name,
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "agent-learning-path-check",
            "X-GitHub-Api-Version": "2022-11-28",
        },
    )
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.load(resp)


def _is_rate_limit(err: urllib.error.HTTPError) -> bool:
    if err.code == 429:
        return True
    headers = err.headers or {}
    return err.code == 403 and headers.get("X-RateLimit-Remaining") == "0"


def check_repo(full_name, cutoff, token=None, fetch=fetch_repo) -> dict:
    """Check one repo. Returns a dict with 'problems' (empty means OK)."""
    result = {"repo": full_name, "full_name": None, "pushed_at": None,
              "stars": None, "problems": []}
    try:
        data = fetch(full_name, token)
    except urllib.error.HTTPError as err:
        if _is_rate_limit(err):
            raise RateLimited(str(err)) from err
        result["problems"].append("missing" if err.code == 404 else f"error: HTTP {err.code}")
        return result
    except (urllib.error.URLError, TimeoutError, ValueError) as err:
        result["problems"].append(f"error: {err}")
        return result

    result["full_name"] = data.get("full_name", full_name)
    result["stars"] = data.get("stargazers_count")
    result["pushed_at"] = data.get("pushed_at")
    if result["full_name"].lower() != full_name.lower():
        result["problems"].append(f"moved to {result['full_name']}")
    if data.get("archived"):
        result["problems"].append("archived")
    pushed = _parse_time(result["pushed_at"])
    if pushed is None or pushed < cutoff:
        result["problems"].append(f"stale: last push {(result['pushed_at'] or 'never')[:10]}")
    return result


def _parse_time(value):
    if not value:
        return None
    return datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)


def format_line(r: dict) -> str:
    label = "OK" if not r["problems"] else r["problems"][0].split(":")[0].split(" ")[0].upper()
    pushed = f"pushed {r['pushed_at'][:10]}" if r["pushed_at"] else ""
    stars = f"{r['stars']:,} stars" if isinstance(r["stars"], int) else ""
    line = f"{label:<8} {r['repo']:<45} {pushed:<18} {stars}".rstrip()
    if r["problems"]:
        line += "  <- " + "; ".join(r["problems"])
    return line


def main(argv=None, fetch=fetch_repo, now=None) -> int:
    parser = argparse.ArgumentParser(description="Re-check the GitHub repos in an awesome list.")
    parser.add_argument("file", nargs="?", default=str(Path(__file__).with_name("README.md")),
                        help="Markdown file with the list (default: README.md next to this script)")
    parser.add_argument("--repo", action="append", default=[],
                        help="check this owner/name instead of a file (repeatable)")
    parser.add_argument("--max-age-days", type=int, default=DEFAULT_MAX_AGE_DAYS,
                        help=f"flag repos with no push in this many days (default {DEFAULT_MAX_AGE_DAYS})")
    parser.add_argument("--since", help="flag repos with no push since this date, YYYY-MM-DD (overrides --max-age-days)")
    parser.add_argument("--json", action="store_true", help="print JSON instead of text")
    args = parser.parse_args(argv)

    now = now or datetime.now(timezone.utc)
    if args.since:
        cutoff = datetime.strptime(args.since, "%Y-%m-%d").replace(tzinfo=timezone.utc)
    else:
        cutoff = now - timedelta(days=args.max_age_days)

    if args.repo:
        repos = args.repo
    else:
        repos = parse_repos(Path(args.file).read_text(encoding="utf-8"))
    if not repos:
        print("No GitHub repo links found.", file=sys.stderr)
        return 2

    token = os.environ.get("GITHUB_TOKEN") or None
    results = []
    try:
        for repo in repos:
            results.append(check_repo(repo, cutoff, token=token, fetch=fetch))
            if not args.json:
                print(format_line(results[-1]), flush=True)
    except RateLimited:
        print("\nGitHub rate limit reached. Set GITHUB_TOKEN and run again.", file=sys.stderr)
        return 2

    flagged = [r for r in results if r["problems"]]
    if args.json:
        print(json.dumps({"cutoff": cutoff.strftime("%Y-%m-%d"), "checked": len(results),
                          "flagged": len(flagged), "results": results}, indent=2))
    else:
        print(f"\n{len(results)} checked, {len(results) - len(flagged)} OK, {len(flagged)} flagged "
              f"(stale = no push since {cutoff:%Y-%m-%d}).")
    return 1 if flagged else 0


if __name__ == "__main__":
    sys.exit(main())

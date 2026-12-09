"""Warn about expiring app-account items by opening GitHub issues."""

from __future__ import annotations

import argparse
import json
import os
import urllib.request
from dataclasses import dataclass
from datetime import date
from pathlib import Path

import yaml

WINDOW_DAYS = 30
LABEL = "expiry-checker"


@dataclass(frozen=True)
class Item:
    name: str
    kind: str
    expires: date
    owner: str


def load_items(path) -> list[Item]:
    data = yaml.safe_load(Path(path).read_text()) or {}
    items = []
    for raw in data.get("items", []):
        expires = raw["expires"]
        if not isinstance(expires, date):
            expires = date.fromisoformat(str(expires))
        items.append(Item(raw["name"], raw["kind"], expires, raw["owner"]))
    return items


def classify(item: Item, today: date, window: int = WINDOW_DAYS) -> str | None:
    days = (item.expires - today).days
    if days < 0:
        return "expired"
    if days <= window:
        return "expiring"
    return None


def marker(item: Item) -> str:
    return f"<!-- expiry-checker:{item.kind}:{item.name}:{item.expires.isoformat()} -->"


def issue_title(item: Item, status: str) -> str:
    if status == "expired":
        return f"Expired: {item.name} expired on {item.expires.isoformat()}"
    return f"Expiring: {item.name} expires on {item.expires.isoformat()}"


def issue_body(item: Item, status: str, today: date) -> str:
    days = (item.expires - today).days
    when = (
        f"expired {-days} day(s) ago" if status == "expired" else f"expires in {days} day(s)"
    )
    return (
        f"{item.name} ({item.kind}) {when}: expiry date {item.expires.isoformat()}.\n"
        f"Owner: @{item.owner}\n\n{marker(item)}"
    )


def run(items, today: date, client, apply: bool = False) -> list[Item]:
    """Return items that got (or, in dry-run, would get) an issue."""
    warnings = [(i, s) for i in items if (s := classify(i, today))]
    handled: list[Item] = []
    existing: str | None = None
    for item, status in warnings:
        title = issue_title(item, status)
        if not apply:
            print(f"DRY-RUN would open: {title} (assignee: {item.owner})")
            handled.append(item)
            continue
        if existing is None:
            existing = "\n".join(i.get("body") or "" for i in client.list_open_issues(LABEL))
        if marker(item) in existing:
            print(f"SKIP existing open issue: {item.name}")
            continue
        client.create_issue(title, issue_body(item, status, today), item.owner, [LABEL])
        print(f"OPENED: {title}")
        handled.append(item)
    return handled


class GitHubClient:
    def __init__(self, repo: str | None = None, token: str | None = None):
        self.repo = repo or os.environ.get("GITHUB_REPOSITORY")
        self.token = token or os.environ.get("GITHUB_TOKEN")
        if not self.token:
            raise SystemExit("GITHUB_TOKEN is required with --apply")
        if not self.repo:
            raise SystemExit("--repo or GITHUB_REPOSITORY is required with --apply")

    def _request(self, url: str, payload: dict | None = None):
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode() if payload is not None else None,
            headers={
                "Authorization": f"Bearer {self.token}",
                "Accept": "application/vnd.github+json",
            },
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.load(resp)

    def list_open_issues(self, label: str) -> list[dict]:
        issues, page = [], 1
        while True:
            url = (
                f"https://api.github.com/repos/{self.repo}/issues"
                f"?state=open&labels={label}&per_page=100&page={page}"
            )
            batch = self._request(url)
            issues.extend(batch)
            if len(batch) < 100:
                return issues
            page += 1

    def create_issue(self, title, body, assignee, labels):
        return self._request(
            f"https://api.github.com/repos/{self.repo}/issues",
            {"title": title, "body": body, "assignees": [assignee], "labels": labels},
        )


def main(argv=None, client=None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--fixture", default="fixtures/accounts.yaml")
    p.add_argument("--today", type=date.fromisoformat, default=None)
    p.add_argument("--apply", action="store_true", help="open real issues")
    p.add_argument("--repo", default=None, help="owner/name")
    args = p.parse_args(argv)
    today = args.today or date.today()
    if args.apply and client is None:
        client = GitHubClient(args.repo)
    run(load_items(args.fixture), today, client, apply=args.apply)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

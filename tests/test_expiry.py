from datetime import date, timedelta
from pathlib import Path

from sandbox.expiry import Item, classify, load_items, main, marker, run

TODAY = date(2026, 1, 1)
FIXTURE = Path(__file__).parent.parent / "fixtures" / "accounts.yaml"


class FakeClient:
    def __init__(self, open_issues=None):
        self.open_issues = open_issues or []
        self.calls = []
        self.created = []

    def list_open_issues(self, label):
        self.calls.append("list")
        return self.open_issues

    def create_issue(self, title, body, assignee, labels):
        self.calls.append("create")
        self.created.append((title, body, assignee, labels))


def item(days):
    return Item("Example cert", "app_store_connect_certificate",
                TODAY + timedelta(days=days), "example-owner-a")


def test_31_days_no_warning():
    assert classify(item(31), TODAY) is None


def test_exactly_30_warns():
    assert classify(item(30), TODAY) == "expiring"


def test_1_day_warns():
    assert classify(item(1), TODAY) == "expiring"


def test_expired_warns():
    assert classify(item(-1), TODAY) == "expired"
    c = FakeClient()
    run([item(-10)], TODAY, c, apply=True)
    assert "Expired" in c.created[0][0]


def test_create_issue_details():
    c = FakeClient()
    run([item(5)], TODAY, c, apply=True)
    title, body, assignee, _ = c.created[0]
    assert assignee == "example-owner-a"
    assert "Example cert" in title and "2026-01-06" in title
    assert "2026-01-06" in body and marker(item(5)) in body


def test_duplicate_skipped():
    c = FakeClient([{"body": f"text\n{marker(item(5))}"}])
    run([item(5)], TODAY, c, apply=True)
    assert c.created == []


def test_dry_run_no_client_calls(capsys):
    c = FakeClient()
    run([item(5)], TODAY, c, apply=False)
    assert c.calls == []
    assert "would open" in capsys.readouterr().out


def test_fixture_covers_kinds():
    kinds = {i.kind for i in load_items(FIXTURE)}
    assert kinds == {"apple_developer_program", "app_store_connect_certificate", "google_play"}


def test_main_dry_run_and_apply(capsys):
    assert main(["--fixture", str(FIXTURE), "--today", "2026-01-01"]) == 0
    assert "would open" in capsys.readouterr().out
    c = FakeClient()
    assert main(["--fixture", str(FIXTURE), "--today", "2026-01-01", "--apply"], client=c) == 0
    assert len(c.created) == 4
    assert all(a.startswith("example-owner-") for _, _, a, _ in c.created)

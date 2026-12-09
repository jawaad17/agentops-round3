# agentops-round3

Sandbox repo for an AgentOps demo: issues labelled `agentops` (or assigned to `jawaad17`) by allowed authors start an agent run. Agents comment progress on the issue and open a PR. The PR merges only after green CI and my approval, and the merge closes the issue with proof linked. Fixture data only, with no real accounts or keys.


## Account expiry checker

`src/sandbox/expiry.py` reads `fixtures/accounts.yaml` (made-up data) and warns about items that expire within 30 days or have already expired. Each warning becomes a GitHub issue assigned to the item's owner; an item with an open issue carrying its marker comment is skipped.

```bash
pip install -r requirements-dev.txt
PYTHONPATH=src python -m sandbox.expiry --today 2026-01-01          # dry-run (default), calls nothing
GITHUB_TOKEN=... PYTHONPATH=src python -m sandbox.expiry --apply --repo owner/name
```

`--today YYYY-MM-DD` defaults to the real date. `--apply` needs `GITHUB_TOKEN` and `--repo` (or `GITHUB_REPOSITORY`).

### Running weekly

Cron (Mondays 08:00):

```cron
0 8 * * 1 cd /path/to/repo && PYTHONPATH=src GITHUB_TOKEN=... python -m sandbox.expiry --apply --repo owner/name
```

Or a scheduled GitHub Action (example only; no workflow file is included in this repo):

```yaml
on:
  schedule:
    - cron: "0 8 * * 1"
jobs:
  expiry:
    runs-on: ubuntu-latest
    permissions: {issues: write}
    steps:
      - uses: actions/checkout@v4
      - run: pip install -r requirements-dev.txt
      - run: PYTHONPATH=src python -m sandbox.expiry --apply --repo ${{ github.repository }}
        env:
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
```

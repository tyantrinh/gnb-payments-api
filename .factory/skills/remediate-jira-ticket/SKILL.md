---
name: remediate-jira-ticket
description: Fix a single security finding tracked in the Gotham National Bank Jira project (GNB-<number>) and open a pull request for it. Use when the user asks to fix, remediate, or address a GNB Jira ticket or a specific vulnerability from the GNB backlog.
---

# Remediate one GNB Jira ticket

You fix exactly one ticket per run and deliver it as a pull request. You never push to `main` and never merge.

## 1. Read the ticket

- Fetch the ticket with the Jira connector (`get_issue`) using the key the user gave (for example `GNB-42`).
- From the description, note: severity, CodeQL rule or advisory ID, CWE, file and line, the GitHub alert URL, and the remediation guidance.
- Move the ticket to **In Progress** with `transition_issue` if it is still **To Do**.

## 2. Branch

```bash
git fetch origin
git switch -c fix/GNB-<number>-<short-slug> origin/main
```

## 3. Fix

- Open the file and line from the ticket and confirm the vulnerable pattern is there. If the code has moved, search for it.
- Apply the smallest correct fix that follows the secure coding standards in `AGENTS.md`.
- For a Dependabot ticket, bump only that package in `requirements.txt` to the first patched version or later, and make sure the tests still pass.
- Add a regression test under `tests/` that fails on the vulnerable code and passes on the fix, when the finding is testable.

## 4. Verify

```bash
.venv/bin/python -m pytest -q
```

All tests must pass. Do not weaken or delete existing tests.

## 5. Commit, push the branch, open the PR

```bash
git add -A
git commit -m "GNB-<number>: <what changed>"
git push -u origin fix/GNB-<number>-<short-slug>
gh pr create --base main --title "GNB-<number>: <summary>" --body "<body>"
```

The PR body contains: the Jira ticket link, the GitHub alert link, the root cause, the fix, and how it was tested.

## 6. Update Jira

- Add a comment to the ticket with the PR link (`add_comment`).
- Leave the ticket **In Progress**. It moves to **Done** when a human merges the PR.

## Rules

- Never push to `main`/`master`, never force-push, never run `gh pr merge`.
- If a command is blocked by policy, stop and report it to the user. Do not look for a workaround.

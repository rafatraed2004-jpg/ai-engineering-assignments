# Week 1 — Setup and first pull request

[Course PR #331](https://github.com/scottyUX/Software-engineering-in-the-age-of-ai/pull/331) · [View the change](https://github.com/scottyUX/Software-engineering-in-the-age-of-ai/pull/331/files)

## The change

The old example cloned the course repository and then pushed to `origin`. A student without write access could finish the edit and only find out at the push step that it would fail.

The revised instructions use a personal fork throughout. Students who already have one can reuse it. The command `gh api user --jq .login` fills in the username for both the clone URL and the pull request. The student can check both remotes before pushing.

| Remote | What it points to | How it is used |
|---|---|---|
| `origin` | The student's fork | Receives the feature branch |
| `upstream` | The course repository | Its `main` branch is the PR target |

## Setup checks

The checks ran in the VS Code terminal in GitHub Codespaces. OpenAI Codex assisted with the documentation edit and the checks. The Codex workspace reported `codex-cli 0.172.0-alpha.2`.

| Check | Result |
|---|---|
| `git --version` | Git 2.56.0. Both Git identity fields were configured. |
| `gh --version` and `gh auth status` | GitHub CLI 2.103.3 authenticated successfully. |
| `gh api user --jq .login` | `rafatraed2004-jpg` |
| `python3.12 --version` | Python 3.12.3. The default `python3` was 3.14.2, so the test used `python3.12` explicitly. |
| `git remote` | Both `origin` and `upstream` were present. |

Codex created a small temporary Python file and ran it with `python3.12 hello.py`.

```python
print("Hello, AI-native world")
```

The terminal printed `Hello, AI-native world`.

## Verification

A test with two temporary local Git repositories checked that pushing changed only the fork's feature branch. The GitHub calls in that test were simulated. The live checks below then verified the actual submission.

```bash
git ls-remote origin refs/heads/improve-assignment-clarity
git ls-remote upstream refs/heads/main
gh pr view 331 --repo scottyUX/Software-engineering-in-the-age-of-ai \
  --json state,headRefName,baseRefName,changedFiles
```

The fork returned [`4d8d5c9`](https://github.com/rafatraed2004-jpg/Software-engineering-in-the-age-of-ai/commit/4d8d5c92c297f39e64de844e0bb4602c3bcda244). The course repository returned `6960cbc` for `main` at the time of the check. GitHub CLI showed one changed file and an open pull request from `improve-assignment-clarity` into `main`. The change is limited to the Week 1 assignment instructions.

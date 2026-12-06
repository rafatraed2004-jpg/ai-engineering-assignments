# Habit tracker review and testing

## Guardrails

Run `black --check .` for formatting, `ruff check .` for linting, and
`python -m pytest -q` for behavior. A scratch test containing a deliberately
false assertion returned exit status 1. The test was discarded from the
deliverable. On the original PR heads, Black flagged two files per branch
and Ruff flagged import ordering. The updated heads pass both tools and
six validation tests and seven summary tests. The combined branch passes
ten tests.

## Pull requests and reviews

- [PR 1 — validation](https://github.com/rafatraed2004-jpg/ai-engineering-assignments/pull/1)
  rejects blank names and invalid dates. The posted AI-assisted review noted
  that `date.fromisoformat` accepts some valid representations outside the
  API's canonical format. The round-trip check and dedicated week-date test
  demonstrate the intended contract. The follow-up Codex pass verified the
  422 response and ran the formatter and linter on the change.
- [PR 2 — weekly summary](https://github.com/rafatraed2004-jpg/ai-engineering-assignments/pull/2)
  counts today and the six preceding days. The posted AI-assisted review
  called out the separate habit isolation case. The test suite exercises
  inclusive boundaries, future dates, and cross-habit isolation. The follow-up
  Codex pass verified the query and test alignment and ran the deterministic
  guardrails.

The static reviewer pointed to additional behavioral scenarios. The actual
formatter, linter, and test runs provided independent pass or fail evidence.
The validation follow-up checked storage effects and verified that a valid
leap day persists. The summary follow-up reproduced an inflated count from
malformed legacy dates, fixed the query, and verified the regression.

- [Codex follow-up on validation](https://github.com/rafatraed2004-jpg/ai-engineering-assignments/pull/1#pullrequestreview-6207937846)
- [Codex follow-up on weekly summary](https://github.com/rafatraed2004-jpg/ai-engineering-assignments/pull/2#pullrequestreview-6207937929)

Codex conducted the follow-up reviews on Rafat's behalf. Any required
student-authored reflection should come from Rafat's own reading.

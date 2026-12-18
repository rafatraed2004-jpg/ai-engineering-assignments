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

| Feature | Reviewed commit | Changes for manual review |
| --- | --- | --- |
| Validation | [5ccec52](https://github.com/rafatraed2004-jpg/ai-engineering-assignments/commit/5ccec525fac2dee1fff9f5a9bb337c6c1954eccf) | [Validation diff](https://github.com/rafatraed2004-jpg/ai-engineering-assignments/pull/1/files) |
| Weekly summary | [6368a54](https://github.com/rafatraed2004-jpg/ai-engineering-assignments/commit/6368a5466c7d5ac2d97a61902943d53436c05d33) | [Summary diff](https://github.com/rafatraed2004-jpg/ai-engineering-assignments/pull/2/files) |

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

## Review evidence

Codex conducted the follow-up reviews. The automated checks covered different questions. Black and Ruff identified formatting and import changes. The initial tests passed even when the weekly count included malformed legacy dates. A reviewer identified the missing case, then a regression test made it reproducible. A passing suite is more informative when the tests cover the examples raised in review.

The student's independent line-by-line observations, comparison with the AI comments and personal reflection are pending.

# Week 6 — Habit tracker

I used ChatGPT and Codex to help with the code, review and tests. The two features check what people enter and count their check-ins over the last seven days.

## PR 1 · Names and dates

A name made up of spaces should be rejected. With dates, the app has to check both the format and whether the day exists. The [AI review](https://github.com/rafatraed2004-jpg/ai-engineering-assignments/pull/1#pullrequestreview-6164671176) pointed out that Python accepts `2026-W01-1` even though the app asks for `YYYY-MM-DD`. The app now checks that the date looks the same after Python reads it and converts it back to text.

The [follow-up](https://github.com/rafatraed2004-jpg/ai-engineering-assignments/pull/1#pullrequestreview-6207937846) checked a valid leap day. The original six tests still passed when Codex temporarily made the app reject every February 29. The new test checks that the app saves February 29, 2024, and rejects February 29, 2023.

## PR 2 · Weekly count

If someone logs two glasses of water today, the weekly total should go up by two. The [AI review](https://github.com/rafatraed2004-jpg/ai-engineering-assignments/pull/2#pullrequestreview-6164671562) mentioned this and suggested checking that other habits stay separate. The [follow-up](https://github.com/rafatraed2004-jpg/ai-engineering-assignments/pull/2#pullrequestreview-6207937929) found that an old entry with a time attached could increase the count by mistake. The query now checks the date format too.

All seven earlier tests passed when Codex temporarily changed the query to count days. The new test logs the same habit twice on one day and checks that the total is two.

## What the tests showed

The AI spotted cases that were easy to miss. Both temporary mistakes still passed the old tests. Adding a test for each example made the problem easy to reproduce. A review suggestion is more useful when a test shows exactly what would go wrong.

## Checks and results

Run `python -m pip install -r requirements.txt` in `week6-habit-tracker` first.

| Command | Purpose |
| --- | --- |
| `python -m black --check .` | Check formatting |
| `python -m ruff check .` | Find issues such as unused imports |
| `python -m pytest -q` | Check API responses and saved data |

Black and Ruff passed. In a separate copy, adding `assert False` gave 1 failure, 12 passes and exit code 1. That stops the build. The submitted tests all passed.

| Change | Code reviewed | New test | Test run |
| --- | --- | --- | --- |
| [PR 1 · Validation](https://github.com/rafatraed2004-jpg/ai-engineering-assignments/pull/1/files) | [5ccec52](https://github.com/rafatraed2004-jpg/ai-engineering-assignments/commit/5ccec525fac2dee1fff9f5a9bb337c6c1954eccf) | [4d67bc9](https://github.com/rafatraed2004-jpg/ai-engineering-assignments/commit/4d67bc96c2d7a47008cdea7093c454111ebc620c) | [7 passed](https://github.com/rafatraed2004-jpg/ai-engineering-assignments/actions/runs/50296116831) |
| [PR 2 · Weekly summary](https://github.com/rafatraed2004-jpg/ai-engineering-assignments/pull/2/files) | [6368a54](https://github.com/rafatraed2004-jpg/ai-engineering-assignments/commit/6368a5466c7d5ac2d97a61902943d53436c05d33) | [08da9f7](https://github.com/rafatraed2004-jpg/ai-engineering-assignments/commit/08da9f7e69f58edc3eb658ebe26672953d795d2d) | [8 passed](https://github.com/rafatraed2004-jpg/ai-engineering-assignments/actions/runs/50296125462) |
| Both features | [Combined project](https://github.com/rafatraed2004-jpg/ai-engineering-assignments/tree/f1ed7a8d94bd1d3f02116d9e7ebb30e9e45b8516/week6-habit-tracker) | [f1ed7a8](https://github.com/rafatraed2004-jpg/ai-engineering-assignments/commit/f1ed7a8d94bd1d3f02116d9e7ebb30e9e45b8516) | [12 passed](https://github.com/rafatraed2004-jpg/ai-engineering-assignments/actions/runs/50296133532) |

*Draft for the student's independent review. The examples above come from the AI reviews and test runs.*

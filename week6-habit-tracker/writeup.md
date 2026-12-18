# Week 6 — Habit tracker

I used ChatGPT and Codex to work on two features. One checks habit names and dates before saving them. The other counts check-ins for the last seven days. ChatGPT reviewed the diffs, and Codex ran the tests and checked what the first reviews missed.

## Checks

From the `week6-habit-tracker` directory, run `python -m pip install -r requirements.txt` once. Then run these three commands.

| Command | What it checks |
| --- | --- |
| `python -m black --check .` | Whether the files need formatting |
| `python -m ruff check .` | Lint problems, such as unused imports |
| `python -m pytest -q` | What the API returns and what it saves |

Black and Ruff passed on both branches and on the combined project. In a temporary copy, Codex added a test containing `assert False`. Pytest reported one failure and 12 passes and exited with code 1. That exit code makes the test step fail. The deliberate failure stayed in the temporary copy.

| Change | Code reviewed | New test | Test run |
| --- | --- | --- | --- |
| [PR 1 · Validation](https://github.com/rafatraed2004-jpg/ai-engineering-assignments/pull/1/files) | [5ccec52](https://github.com/rafatraed2004-jpg/ai-engineering-assignments/commit/5ccec525fac2dee1fff9f5a9bb337c6c1954eccf) | [4d67bc9](https://github.com/rafatraed2004-jpg/ai-engineering-assignments/commit/4d67bc96c2d7a47008cdea7093c454111ebc620c) | [7 passed](https://github.com/rafatraed2004-jpg/ai-engineering-assignments/actions/runs/50296116831) |
| [PR 2 · Weekly summary](https://github.com/rafatraed2004-jpg/ai-engineering-assignments/pull/2/files) | [6368a54](https://github.com/rafatraed2004-jpg/ai-engineering-assignments/commit/6368a5466c7d5ac2d97a61902943d53436c05d33) | [08da9f7](https://github.com/rafatraed2004-jpg/ai-engineering-assignments/commit/08da9f7e69f58edc3eb658ebe26672953d795d2d) | [8 passed](https://github.com/rafatraed2004-jpg/ai-engineering-assignments/actions/runs/50296125462) |
| Both features | [Combined project](https://github.com/rafatraed2004-jpg/ai-engineering-assignments/tree/f1ed7a8d94bd1d3f02116d9e7ebb30e9e45b8516/week6-habit-tracker) | [f1ed7a8](https://github.com/rafatraed2004-jpg/ai-engineering-assignments/commit/f1ed7a8d94bd1d3f02116d9e7ebb30e9e45b8516) | [12 passed](https://github.com/rafatraed2004-jpg/ai-engineering-assignments/actions/runs/50296133532) |

## PR 1 · Which dates should the app accept?

The [first review](https://github.com/rafatraed2004-jpg/ai-engineering-assignments/pull/1#pullrequestreview-6164671176) caught a detail in Python's date parser. It accepts `2026-W01-1` as a real date. The API asks for `YYYY-MM-DD`, so the code converts the parsed date back to a string and compares it with the input. The week-date test checks the 422 response and the error message.

The [follow-up review](https://github.com/rafatraed2004-jpg/ai-engineering-assignments/pull/1#pullrequestreview-6207937846) also checked a valid leap day. That check was missing from the saved tests. In a temporary copy, Codex made the app reject every February 29. All six existing tests still passed. The new test sends both `2023-02-29` and `2024-02-29`, then reads the check-ins back. Only the 2024 date should appear. This caught the temporary mistake and passed on the actual code.

## PR 2 · What counts as a check-in?

The [first review](https://github.com/rafatraed2004-jpg/ai-engineering-assignments/pull/2#pullrequestreview-6164671562) suggested checking that one habit's entries never affect another habit's total. It also pointed out that two check-ins on the same day should both count. The [follow-up review](https://github.com/rafatraed2004-jpg/ai-engineering-assignments/pull/2#pullrequestreview-6207937929) caught a different problem. An old timestamp could fall inside the date range and inflate the count. The query now checks the date format as well as the habit and the seven-day window.

The earlier tests used separate dates for the entries that counted. Changing the query to count distinct days still passed all seven tests in a temporary copy. The new test logs water twice on the same day and expects a count of two. That gives a different result if someone accidentally changes the feature to count active days.

## What the tests showed

Both temporary mistakes passed the original tests. The AI review raised useful examples, but a comment about a case can easily get lost. Turning each example into a test made it possible to check the advice against a deliberately wrong version. For a change to the counting rule, the result of the two-entry test is stronger evidence than a reviewer saying the query looks right.

The comparisons above describe the AI reviews and test results. The student's independent review is pending.

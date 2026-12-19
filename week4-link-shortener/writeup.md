# Counting visits to a short link

## Planning the change

The shortener already creates a code and redirects a visitor to the saved URL. The new feature answers a small question about that existing link. How many times has someone followed it? A new code should start at zero. Reading its statistics should leave the count alone. Each successful redirect should add one, and an unknown code should return 404.

Codex used the repository’s `implement-feature` workflow. The plan covered the two files that define this behavior, `main.py` and `tests/test_main.py`. One question changed the scope of testing. What happens if someone already has a database full of short links when the updated service starts?

## What the agent reads

The root `AGENTS.md` describes the FastAPI service, its SQLite database, the file layout and the commands to install, run and test it. Codex reads project guidance when it starts in this project directory. The boundaries matter even for a small change. A user can get a count through an API request without setting up accounts or a separate analytics service.

The instructions under `tests/AGENTS.md` apply to work in the tests directory. They call for fresh records, independent tests and assertions through the public API. When starting Codex in the project root, the workflow can read the nested file explicitly before editing tests. These details help someone writing assertions and would add little to a documentation edit.

The reusable procedure lives in `.agents/skills/implement-feature/SKILL.md`. Codex can discover it by its name and description. Invoking `$implement-feature` gives the agent a sequence to follow. Read the task, inspect the current behavior, identify affected files, demonstrate a failure, implement the change and run the suite. Finish by reporting the results and risks.

## Implementation and review

The counter test failed against a scratch copy of the starter because the statistics request returned 404 for an existing code. The implementation added `GET /stats/{code}` and increments the counter in a single SQL update during redirect. The test follows the same link twice, checks both 307 responses and expects a final count of two.

Creating a table with the new column only helps fresh installations. The upgrade test creates an older database with one saved link and starts two initializers in parallel. A SQLite write transaction keeps the schema check and upgrade together. The test then verifies that the old URL survives and its first visit counts.

**Review verdict — ACCEPT.** All six tests passed. The most useful result of planning was the upgrade case. A fresh database would have hidden the problem. Keeping that case in the suite gives the next contributor a way to check compatibility whenever the schema changes.

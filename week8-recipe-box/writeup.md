# Recipe Box sprint

## Concurrent worktrees

Codex started from the course Recipe Box starter. Shopping list and tag
filtering used independent worktrees and ran concurrently on December 6, 2026.

| Task | Worktree branch | Türkiye time | Branch result |
| --- | --- | --- | --- |
| Shopping list | `recipe-shopping` | 05:36:57–05:37:38 | `34a0c3a`, 13 tests passed |
| Tag filtering | `recipe-tag` | 05:37:02–05:37:23 | `95039ba`, 4 tests passed |

Both agents could edit and commit within their own worktree and run local tests.
Each kept its new tests in a separate file. The shopping route and tag filter
touched different parts of `main.py` and cherry-picked without conflict. In
the coursework repo, Codex kept the existing shopping-list response as an
array and retained the original validation status.

## Generator–critic transcript

The generator could edit, test, and commit in `recipe-scaling`. The supervising
Codex session reviewed the commits for correctness, tests, and clarity and
controlled integration. The messages below summarize the actual exchanges.

1. **Initial generator version** `d4586ce`. Added the scaling endpoint for
   integer and decimal quantities with a positive factor and tests for
   nonquantified ingredients. The worktree suite passed 12 tests.
2. **Critic, round 1.** The regular expression leaves a common quantity such as
   `1/2 cup milk` untouched. Extract the parsing from the route, support simple
   fractions with valid denominators, and test unsupported cases.
   **Generator** `70489e2`. Added a focused helper, scaled simple fractions,
   preserved unsupported forms, and added an endpoint regression test.
   The worktree suite passed 13 tests.
3. **Critic, round 2.** Float arithmetic loses integer precision and can round
   positive products to zero. Preserve decimal quantities, check the supported
   magnitude before formatting, and add regressions.
   **Generator** `eb8af6d`. Switched to Decimal, added exact-integer and small
   quantity tests, and verified both fail on the preceding revision.
   The worktree suite passed 15 tests.
4. **Critic sign-off.** The revised scaling handles supported formats, preserves
   stored recipes, and handles extremes explicitly. The three feature branches
   together passed 26 tests in the lab. The coursework integration passed 29.

## Reflection notes from the Codex run

Worktree isolation made it possible to run separate tests without competing
for a checkout. Separating test files kept integration simple even though
all three features touched the same backend module. The critic found format
and precision gaps that the initial happy-path tests missed. Integration
still needed a check against the established shopping-list API.

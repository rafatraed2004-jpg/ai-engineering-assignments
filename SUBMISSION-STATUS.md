# Submission status

This branch records Codex-assisted work. Use each course brief and your
course portal to verify submission. Publishing a GitHub branch does not
record a submission in the portal.

| Assignment | Evidence and status |
| --- | --- |
| Week 1 environment | [Course PR #331](https://github.com/scottyUX/Software-engineering-in-the-age-of-ai/pull/331) is open. |
| Week 2 Spec Kit | [Page, artifacts, and convergence review](spec-kit-week2/writeup.md). Seven Node checks and a headless Chromium walkthrough passed. |
| Week 3 prompting | [Prompts and model results](week3-prompting/writeup.md). The course [Ollama CI job](https://github.com/rafatraed2004-jpg/ai-engineering-assignments/actions/runs/47053659452/job/144071568447) also passed. |
| Week 3 Gemini CLI | [Source notes and baseline](week3-gemini-notes.md) and [draft fork branch](https://github.com/rafatraed2004-jpg/Software-engineering-in-the-age-of-ai/tree/week3-rafatraed2004-jpg/assignments/03-anatomy-of-coding-agents/gemini-cli-dissection/work). The pinned Gemini CLI session, telemetry, and course PR require an authorized Gemini API key. The brief calls for submitting that PR link in Canvas. |
| Week 4 codebase structure | [Link-shortener feature and verification](week4-link-shortener/writeup.md). Six tests passed, including upgrade of an existing SQLite database. |
| Week 5 MCP | [Writeup and agent tool transcript](week5-mcp/writeup.md). Two unit tests and two live tool calls passed. |
| Week 6 code review | [Writeup](week6-habit-tracker/writeup.md), [validation PR](https://github.com/rafatraed2004-jpg/ai-engineering-assignments/pull/1), [summary PR](https://github.com/rafatraed2004-jpg/ai-engineering-assignments/pull/2). Codex posted both follow-up reviews on Rafat's behalf. Format and lint passed, along with seven validation tests, eight summary tests, and twelve tests on the combined branch. |
| Week 7 defensive security | [Scan comparison and verification](week7-bookstore/writeup.md). The rerun reported zero static findings, the targeted dependency audit was clean, and ten defensive tests passed. The live course example produced the requested marker on the starter and a neutral response on the revised endpoint. |
| Week 8 orchestration | [Concurrent worktree and critic evidence](week8-recipe-box/writeup.md). The finished coursework integration passed 29 tests. |
| Week 9 software factory | [Event RSVP implementation and critique](event-rsvp/writeup.md). Seven tests and a headless Chromium walkthrough passed. An authorized Bolt session is needed for the required Bolt export. |
| Week 10 model gateway | [Local model routing, fallback, and benchmark](week10-gateway/writeup.md). All four unit tests passed. The CSV contains 20 routed requests and 10 baseline requests. Mean latency decreased by 8.4% for the measured workload. |

## Remaining steps

1. **Week 3 Gemini lab.** Sign in to [Google AI Studio](https://aistudio.google.com/apikey)
   and make an authorized Gemini API key available through a secure environment
   or local terminal. Keep the key out of chat, GitHub, and course files.
   The fork checkout is ready with Gemini CLI 0.64.0 and the expected baseline
   of 12 passing and two failing tests. The remaining work is the pinned model
   session, redacted evidence, and instructor-facing PR. [Gemini brief](https://github.com/scottyUX/Software-engineering-in-the-age-of-ai/blob/main/assignments/03-anatomy-of-coding-agents/gemini-cli-dissection/assignment.md)
2. **Week 9 Bolt.** Sign in to [Bolt](https://bolt.new/) to generate the app from
   the course starter prompt. The exported project then needs a run and two
   genuine findings and fixes. The existing RSVP tests cover CRUD, validation,
   persistence, and the last available seat. [Starter prompt](https://github.com/scottyUX/Software-engineering-in-the-age-of-ai/blob/main/assignments/09-software-factory-and-the-future/starter/PROMPT.md)
3. **Week 6 review.** Both reviews are posted and attributed to Codex. Review both diffs line by line, then add your own comparison and reflection. [Validation review](https://github.com/rafatraed2004-jpg/ai-engineering-assignments/pull/1#pullrequestreview-6207937846) · [Summary review](https://github.com/rafatraed2004-jpg/ai-engineering-assignments/pull/2#pullrequestreview-6207937929)

## Course pull requests

- [Week 1 · #331](https://github.com/scottyUX/Software-engineering-in-the-age-of-ai/pull/331)
- [Week 2 · #514](https://github.com/scottyUX/Software-engineering-in-the-age-of-ai/pull/514)
- [Week 3 prompting · #515](https://github.com/scottyUX/Software-engineering-in-the-age-of-ai/pull/515)
- [Week 4 · #516](https://github.com/scottyUX/Software-engineering-in-the-age-of-ai/pull/516)
- [Week 5 · #517](https://github.com/scottyUX/Software-engineering-in-the-age-of-ai/pull/517)
- [Week 6 draft, awaiting independent review · #519](https://github.com/scottyUX/Software-engineering-in-the-age-of-ai/pull/519)
- [Week 7 · #520](https://github.com/scottyUX/Software-engineering-in-the-age-of-ai/pull/520)
- [Week 8 · #518](https://github.com/scottyUX/Software-engineering-in-the-age-of-ai/pull/518)
- [Week 10 · #521](https://github.com/scottyUX/Software-engineering-in-the-age-of-ai/pull/521)

The separate Gemini CLI exercise is still pending. The course brief asks for its PR link on Canvas. Portal submissions and grades are unverified.

# Bookstore security review

## Scan results

Semgrep Community Edition with `--config auto` reported three code findings
on the course starter: wildcard CORS and two rules on the same SQL query.
The same scan on this project reported zero findings and zero scan errors.
Those results describe the enabled Semgrep rules.

A targeted `pip-audit` run separately checked the dependency change. The
starter's `requests==2.25.1` reported advisories including
`PYSEC-2023-74` and `PYSEC-2026-2275`, along with advisories in its
resolved dependencies. The tested `requests==2.34.2` environment and its
resolved dependencies reported no known vulnerabilities. The requirement
uses that tested version as the minimum.

## Remediations

| Location | Finding and change |
| --- | --- |
| `main.py`, CORS setup | The wildcard CORS rule pointed to the credential-enabled configuration. Allowed origins are now restricted to the local demo and credentialed requests are disabled. |
| `main.py`, `search_books` | The formatted SQL and raw query rules both flagged the string-built query. The query now uses a bound parameter and the test verifies a quote in a search term is treated as data. |
| `requirements.txt` | Updated Requests to the audited version range. A separate dependency audit verified the selected version. |

The code also reads configuration secrets from environment variables and
inserts review content with DOM text nodes. These are manual review findings.
Codex reviewed the existing AI-assisted changes, updated the dependency
minimum, and reran the scans and tests.

## Review summarizer

Review text is passed in a JSON field apart from the model's system message.
The endpoint enforces an input length, checks the model response type, and
returns bounded plain text or a neutral response. A normal review and an
invalid response type were verified with mocked model calls. Follow-up
checks covered empty, oversized, and multiline text plus an upstream
timeout. All ten tests passed. They verify handling at the application
boundary. They provide no evidence that
a live model resists prompt injection. The requested live attack demonstration
remains outstanding.

## Reflection notes from the Codex run

AI helped identify and explain concrete changes to the query and response
handling. Tool output still required manual interpretation because two
scan rules pointed at the same SQL statement. Model calls add another
boundary that deterministic input and output checks can narrow. Passing a
static scan leaves model behavior and configuration for separate verification.

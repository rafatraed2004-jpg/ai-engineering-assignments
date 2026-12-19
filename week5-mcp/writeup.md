# MCP Data Explorer

The server exposes `search_countries` and `get_country_details` over
MCP STDIO. Both use the open country dataset and verify inputs before
fetching it. Missing searches return an empty list. A missing exact country
or an upstream error returns a structured error. The server validates the
dataset before caching a successful fetch.

Two mocked unit tests and the live `verify_stdio.py` driver passed. The
MCP Python client starts a subprocess with a restricted environment, so the
driver now passes the parent's proxy and certificate settings explicitly.
That fixed the live country fetch without exposing the environment in logs.

[Agent transcript](agent-transcript.txt) records a Qwen2.5-Coder 1.5B agent
choosing both MCP tools, supplying Germany as the argument, and receiving
the corresponding results. The first pilot picked search for the detail
request too. Explicit examples and a check for the required fields made
the distinction testable. Reproduce the session with `python agent_demo.py`
using the local strong-model endpoint from Week 10. `DEMO_MODEL` and
`DEMO_API_BASE` override the defaults.

## Reflection notes from the Codex run

The MCP server bounds the agent's data access to its exposed tools. The
agent still needed clear tool descriptions to choose between a search and
a lookup. Checking the result shape caught a successful call that returned
insufficient context.

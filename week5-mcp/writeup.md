# MCP data explorer

The server checks input and validates the upstream response before caching it. Timeout and HTTP errors are handled as structured responses. A missing search returns an empty list; a missing exact country returns an error object. Tests use mocked data and a timeout.

AI-assisted code. Run pytest and register both tools in an MCP client. Actual agent transcript and local verification are pending.

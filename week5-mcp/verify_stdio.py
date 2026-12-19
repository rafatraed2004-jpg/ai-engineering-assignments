"""Exercise the actual MCP protocol over STDIO, without an LLM."""
import asyncio
import json
import os
import sys
from pathlib import Path
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

def server_parameters() -> StdioServerParameters:
    network_keys = (
        "HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "NO_PROXY",
        "http_proxy", "https_proxy", "all_proxy", "no_proxy",
        "SSL_CERT_FILE", "SSL_CERT_DIR",
    )
    network_environment = {key: os.environ[key] for key in network_keys if key in os.environ}
    return StdioServerParameters(
        command=sys.executable,
        args=[str(Path(__file__).with_name("server.py"))],
        env=network_environment,
    )


async def main():
    async with stdio_client(server_parameters()) as (reader, writer):
        async with ClientSession(reader, writer) as session:
            await session.initialize()
            tools = await session.list_tools()
            print("Registered:", [t.name for t in tools.tools])
            for name, args in [
                ("search_countries", {"query": "Germany"}),
                ("get_country_details", {"name": "Germany"}),
                ("get_country_details", {"name": "missing-country"}),
            ]:
                response = await session.call_tool(name, args)
                result = response.structuredContent or response.content
                print("CALL", name, json.dumps(args))
                print("RESULT", response.model_dump_json())
                assert not response.isError
                assert ("Germany" if "missing-country" not in args.values() else "country not found") in response.model_dump_json()
if __name__ == "__main__":
    asyncio.run(main())

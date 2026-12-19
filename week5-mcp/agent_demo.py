"""Run two supervised tool selections with an OpenAI-compatible local model."""
import asyncio
import json
import os

import httpx
from mcp import ClientSession
from mcp.client.stdio import stdio_client

from verify_stdio import server_parameters

QUESTIONS = [
    "List countries whose name contains Germ. Search for Germ.",
    "Get country details for Germany: currencies, languages, and borders.",
]


async def main():
    model = os.getenv("DEMO_MODEL", "qwen2.5-coder-1.5b")
    endpoint = os.getenv("DEMO_API_BASE", "http://127.0.0.1:3102/v1")
    print(f"Model: {model}")
    async with (
        httpx.AsyncClient(timeout=100, trust_env=False) as client,
        stdio_client(server_parameters()) as (reader, writer),
        ClientSession(reader, writer) as session,
    ):
        await session.initialize()
        tools = {tool.name: tool for tool in (await session.list_tools()).tools}
        reference = {
            "search_countries": "partial name search. Set value to the search fragment.",
            "get_country_details": "details for one known country. Set value to its full name.",
        }
        for question in QUESTIONS:
            print("User:", question, flush=True)
            reply = await client.post(
                endpoint.rstrip("/") + "/chat/completions",
                json={
                    "model": model,
                    "messages": [
                        {
                            "role": "system",
                            "content": "Choose one MCP tool. Available tools: "
                            + json.dumps(reference)
                            + '. Return JSON with keys "tool" and "value".\n'
                            'Example: Find names containing "Spa" -> '
                            '{"tool":"search_countries","value":"Spa"}.\n'
                            'Example: Get currencies and borders for France -> '
                            '{"tool":"get_country_details","value":"France"}.',
                        },
                        {"role": "user", "content": question},
                    ],
                    "temperature": 0,
                    "max_tokens": 100,
                    "response_format": {
                        "type": "json_schema",
                        "json_schema": {
                            "name": "tool_selection",
                            "schema": {
                                "type": "object",
                                "properties": {
                                    "tool": {"enum": list(reference)},
                                    "value": {"type": "string"},
                                },
                                "required": ["tool", "value"],
                                "additionalProperties": False,
                            },
                        },
                    },
                },
            )
            reply.raise_for_status()
            selection = json.loads(reply.json()["choices"][0]["message"]["content"])
            name = selection["tool"]
            if name not in reference or name not in tools:
                raise RuntimeError("Model selected a tool outside the allowlist")
            key = "query" if name == "search_countries" else "name"
            args = {key: selection["value"]}
            print("Agent tool call:", name, json.dumps(args), flush=True)
            result = await session.call_tool(name, args)
            payload = result.structuredContent
            if payload is None and len(result.content) == 1 and result.content[0].type == "text":
                payload = json.loads(result.content[0].text)
            rendered = json.dumps(payload, ensure_ascii=False)
            print("MCP result:", rendered, flush=True)
            if result.isError or "Germany" not in rendered:
                raise RuntimeError("The tool did not return the expected country")
            if "currencies" in question and not {
                "currencies", "languages", "borders"
            }.issubset(payload or {}):
                raise RuntimeError("The response did not provide the requested details")


if __name__ == "__main__":
    asyncio.run(main())

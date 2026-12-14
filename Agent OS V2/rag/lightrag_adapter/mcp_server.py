"""غلاف MCP رقيق عبر stdio يستدعي المنطق المشترك في scripts/rag_query.py."""

from __future__ import annotations

import asyncio
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from rag_query import SCHEMA_PATH, execute_query

SCHEMA = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))


def call_query_tool(arguments: dict) -> dict:
    """تنفيذ متكافئ تماماً مع CLI لعقد query_expert_graph v1.0."""
    return execute_query(arguments)


async def serve() -> None:
    from mcp import types
    from mcp.server import Server
    from mcp.server.stdio import stdio_server

    server = Server("agent-os-lightrag")

    @server.list_tools()
    async def list_tools():
        return [
            types.Tool(
                name="query_expert_graph",
                description="استرجاع أدلة تخصصية عبر LightRAG وفق عقد v1.0.",
                inputSchema=SCHEMA["$defs"]["Input"],
                outputSchema=SCHEMA["$defs"]["Output"],
                annotations=types.ToolAnnotations(readOnlyHint=True, openWorldHint=False),
            )
        ]

    @server.call_tool(validate_input=False)
    async def call_tool(name: str, arguments: dict):
        if name != "query_expert_graph":
            raise ValueError("الأداة المطلوبة غير متوفرة")
        output = await asyncio.to_thread(call_query_tool, arguments)
        visible = json.dumps(output, ensure_ascii=False, separators=(",", ":"))
        return types.CallToolResult(
            structuredContent=output,
            content=[types.TextContent(type="text", text=visible)],
        )

    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())


if __name__ == "__main__":
    asyncio.run(serve())

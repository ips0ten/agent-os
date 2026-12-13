"""Read-only MCP stdio service for the shared expert graph contract."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import asyncio
import json
import sqlite3
import sys
from pathlib import Path
from time import perf_counter

from jsonschema import ValidationError
from mcp import types
from mcp.server import Server
from mcp.server.stdio import stdio_server

from .contract import SCHEMAS
from .retrieval import Retriever


class Stdin:
    def __init__(self, reader):
        self.reader = reader

    def __aiter__(self):
        return self

    async def __anext__(self):
        line = await self.reader.readline()
        if not line:
            raise StopAsyncIteration
        return line.decode("utf-8", errors="replace")


class Stdout:
    async def write(self, line):
        sys.stdout.buffer.write(line.encode("utf-8"))

    async def flush(self):
        sys.stdout.buffer.flush()


async def serve(retriever):
    server = Server("agent-os-expert-graph")
    slots = asyncio.Semaphore(4)
    loop = asyncio.get_running_loop()

    @server.list_tools()
    async def list_tools():
        return [types.Tool(
            name="query_expert_graph",
            description="استرجاع أدلة تخصصية مستندة إلى مصادر، ضمن ميزانية سياق محددة.",
            inputSchema=SCHEMAS["Input"], outputSchema=SCHEMAS["Output"],
            annotations=types.ToolAnnotations(readOnlyHint=True, openWorldHint=False),
        )]

    @server.call_tool(validate_input=False)
    async def call_tool(name, arguments):
        if name != "query_expert_graph":
            raise ValueError("الأداة المطلوبة غير متوفرة")
        started = perf_counter()
        async with slots:
            try:
                future = pool.submit(retriever.search, arguments)
                while not future.done():
                    await asyncio.sleep(0.001)
                output, _ = future.result()
            except ValidationError:
                raise ValueError("المدخلات لا تطابق عقد query_expert_graph v1.0") from None
            except (OSError, RuntimeError, sqlite3.Error) as error:
                raise ValueError("تعذر الوصول إلى فهرس الأدلة") from error
        output["timing_ms"] = round((perf_counter() - started) * 1000)
        visible = json.dumps(output, ensure_ascii=False, separators=(",", ":"))
        return types.CallToolResult(
            structuredContent=output,
            content=[types.TextContent(type="text", text=visible)],
        )

    transport = None
    options = {}
    if sys.platform != "win32":
        reader = asyncio.StreamReader(limit=64 * 1024)
        transport, _ = await loop.connect_read_pipe(
            lambda: asyncio.StreamReaderProtocol(reader), sys.stdin.buffer
        )
        options = {"stdin": Stdin(reader), "stdout": Stdout()}
    try:
        with ThreadPoolExecutor(max_workers=4) as pool:
            async with stdio_server(**options) as (read_stream, write_stream):
                await server.run(read_stream, write_stream, server.create_initialization_options())
    finally:
        if transport is not None:
            transport.close()


def main():
    parser = argparse.ArgumentParser(description="خادم أدلة MCP للقراءة عبر stdio")
    parser.add_argument("--db", required=True, type=Path)
    parser.add_argument("--model-dir", type=Path)
    parser.add_argument("--workspace-profile")
    args = parser.parse_args()
    retriever = Retriever(args.db, args.model_dir, args.workspace_profile)
    asyncio.run(serve(retriever))


if __name__ == "__main__":
    main()

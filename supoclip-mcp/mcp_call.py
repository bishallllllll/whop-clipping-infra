#!/usr/bin/env python3
"""SupoClip MCP client — connects to the VM's MCP server via the SSH tunnel.

Usage:
    mcp_call.py <tool_name> [json_args]
    mcp_call.py --list

The tunnel (localhost:19100 -> VM:9100) must be up. Bearer token required.
"""
import asyncio
import json
import os
import sys

def _load_token():
    tok = os.environ.get("SUPOCLIP_API_KEY")
    if tok:
        return tok
    # Fallback: ~/workspace/supoclip-mcp/.env (0600, saved per Bishal 2026-10-19)
    try:
        env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
        with open(env_path) as f:
            for line in f:
                line = line.strip()
                if line.startswith("SUPOCLIP_API_KEY="):
                    return line.split("=", 1)[1].strip().strip('"').strip("'")
    except OSError:
        pass
    return ""


TOKEN = _load_token()
MCP_URL = "http://localhost:19100/sse"


async def call_tool(name, args):
    from mcp import ClientSession
    from mcp.client.sse import sse_client

    headers = {"Authorization": f"Bearer {TOKEN}"} if TOKEN else {}
    async with sse_client(MCP_URL, headers=headers) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            result = await session.call_tool(name, args)
            out = []
            for c in result.content:
                if hasattr(c, "text"):
                    out.append(c.text)
                else:
                    out.append(str(c))
            return "\n".join(out)


async def list_tools():
    from mcp import ClientSession
    from mcp.client.sse import sse_client

    headers = {"Authorization": f"Bearer {TOKEN}"} if TOKEN else {}
    async with sse_client(MCP_URL, headers=headers) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = await session.list_tools()
            return [(t.name, (t.description or "")[:80]) for t in tools.tools]


async def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--list":
        for name, desc in await list_tools():
            print(f"{name} | {desc}")
        return
    name = sys.argv[1]
    args = json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}
    print(await call_tool(name, args))


asyncio.run(main())

import asyncio
import json
import sys
import ollama
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client
MCP_URL = "http://127.0.0.1:8000/mcp"
DEFAULT_MODEL = "qwen2.5-coder:14b"
def _mcp_to_ollama_tools(mcp_tools) -> list[dict]:
"""Converts FastMCP tool schemas into Ollama's expected JSON schema format."""
ollama_tools = []
for tool in mcp_tools:
ollama_tools.append({
"type": "function",
"function": {
"name": tool.name,
"description": tool.description or "",
"parameters": tool.inputSchema,
},
})
return ollama_tools
async def run_agent(prompt: str, model: str = DEFAULT_MODEL):
async with streamablehttp_client(MCP_URL) as (read_stream, write_stream, _):
async with ClientSession(read_stream, write_stream) as session:
await session.initialize()

1. Discover tools exposed by FastMCP

tools_resp = await session.list_tools()
ollama_tools = _mcp_to_ollama_tools(tools_resp.tools)
messages = [
{
"role": "system",
"content": (
"You are an expert systems programmer working with Lux9, "
"flux9, lumen9, pureC, and AWS. Always search the docs "
"before guessing Lux syntax, and validate any generated "
".lux code with check_lux_syntax and lint_lux_code."
),
},
{"role": "user", "content": prompt},
]
    # 2. Agent loop: allow Ollama to call MCP tools iteratively
    while True:
        response = ollama.chat(
            model=model,
            messages=messages,
            tools=ollama_tools,
        )
        msg = response["message"]
        messages.append(msg)

        tool_calls = msg.get("tool_calls")
        if not tool_calls:
            print("\n" + msg["content"])
            break

        for call in tool_calls:
            fn_name = call["function"]["name"]
            fn_args = call["function"]["arguments"]
            print(f"[MCP Tool Call] {fn_name}({json.dumps(fn_args)})")

            result = await session.call_tool(fn_name, fn_args)
            tool_output = "\n".join(
                block.text for block in result.content if hasattr(block, "text")
            )

            messages.append({
                "role": "tool",
                "content": tool_output,
            })
if name == "main":
user_prompt = (
" ".join(sys.argv[1:])
if len(sys.argv) > 1
else "Write a Lux script that uploads a JSON status report to S3 using STS temporary credentials, then validate and lint it."
)
asyncio.run(run_agent(user_prompt))



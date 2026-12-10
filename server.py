import os
import re
import sqlite3
import subprocess
import tempfile
from pathlib import Path
from fastapi import FastAPI
from fastmcp import FastMCP
from indexer import DB_PATH, build_index

Configure paths to your compiled Lux binaries via env vars or defaults

LUXCHECK_BIN = os.getenv("LUXCHECK_BIN", "luxcheck")
LUXLINT_BIN = os.getenv("LUXLINT_BIN", "luxlint")
mcp = FastMCP("Lux9-DevOps-Knowledge")
app = FastAPI(title="Lux9 & AWS MCP Server")
def _run_lux_tool(binary: str, code: str) -> dict:
"""Writes code to a temp .lux file and runs a static analyzer safely."""
tmp_path = None
try:
with tempfile.NamedTemporaryFile(
mode="w", suffix=".lux", delete=False, encoding="utf-8"
) as tmp:
tmp.write(code)
tmp_path = tmp.name
proc = subprocess.run(
    [binary, tmp_path],
    capture_output=True,
    text=True,
    timeout=5,
)
# Clean temp path from compiler diagnostics for cleaner LLM output
stdout = proc.stdout.replace(tmp_path, "script.lux").strip()
stderr = proc.stderr.replace(tmp_path, "script.lux").strip()
output = "\n".join(filter(None, [stdout, stderr]))

return {
    "exit_code": proc.returncode,
    "output": output or "OK (no issues reported).",
}
except FileNotFoundError:
return {
"exit_code": -1,
"output": f"Binary '{binary}' not found. Set LUXCHECK_BIN / LUXLINT_BIN.",
}
except subprocess.TimeoutExpired:
return {"exit_code": -1, "output": f"'{binary}' timed out after 5 seconds."}
finally:
if tmp_path and os.path.exists(tmp_path):
os.remove(tmp_path)
@mcp.tool()
def search_docs(query: str, project: str = "", limit: int = 3) -> str:
"""
Search Markdown docs for Lux9, flux9, lumen9, pureC, or AWS examples.
Optional project filter: 'lux', 'flux9', 'lumen9', 'pureC', 'aws'.
"""
conn = sqlite3.connect(DB_PATH)
clean_query = " OR ".join(re.findall(r"\w+", query))
if not clean_query:
return "No valid search terms provided."
safe_limit = max(1, min(limit, 5))
if project:
sql = """
SELECT project, source, heading, content FROM chunks
WHERE chunks MATCH ? AND project = ?
ORDER BY rank LIMIT ?
"""
rows = conn.execute(sql, (clean_query, project, safe_limit)).fetchall()
else:
sql = """
SELECT project, source, heading, content FROM chunks
WHERE chunks MATCH ?
ORDER BY rank LIMIT ?
"""
rows = conn.execute(sql, (clean_query, safe_limit)).fetchall()
conn.close()
if not rows:
return f"No documentation found for '{query}'."
results = [
f"[{proj}/{src} -> {head}]\n{body}" for proj, src, head, body in rows
]
return "\n\n---\n\n".join(results)
@mcp.tool()
def list_knowledge_topics() -> str:
"""List indexed projects and Markdown files to avoid broad searches."""
conn = sqlite3.connect(DB_PATH)
rows = conn.execute(
"SELECT DISTINCT project, source FROM chunks ORDER BY project, source"
).fetchall()
conn.close()
if not rows:
return "Knowledge base is empty. Run sync_docs.sh and POST /reindex."
return "\n".join([f"- {p}: {s}" for p, s in rows])
@mcp.tool()
def check_lux_syntax(code: str) -> str:
"""
Validate Lux9 source code syntax and 256-identifier chunk limits using luxcheck.
"""
res = _run_lux_tool(LUXCHECK_BIN, code)
status = "VALID" if res["exit_code"] == 0 else f"ERROR (code {res['exit_code']})"
return f"[{status}]\n{res['output']}"
@mcp.tool()
def lint_lux_code(code: str) -> str:
"""
Run static lint checks (unused vars, unreachable code, duplicate functions,
shadowed globals) on Lux9 code using luxlint.
"""
res = _run_lux_tool(LUXLINT_BIN, code)
code_map = {
0: "CLEAN",
1: "WARNINGS",
64: "USAGE ERROR",
65: "COMPILE ERROR",
}
status = code_map.get(res["exit_code"], f"EXIT {res['exit_code']}")
return f"[{status}]\n{res['output']}"
@app.post("/reindex")
def reindex_docs():
"""Rebuild the SQLite FTS5 index after updating Markdown docs."""
count = build_index()
return {"status": "ok", "indexed_chunks": count}
@app.get("/health")
def health():
return {"status": "ok", "db_exists": Path(DB_PATH).exists()}

Build initial index if missing and mount FastMCP Streamable HTTP

if not Path(DB_PATH).exists():
build_index()
app.mount("/mcp", mcp.http_app())


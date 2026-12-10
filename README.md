Lux9 & AWS Knowledge MCP Server

A lightweight FastAPI + FastMCP server providing token-efficient Markdown RAG (via SQLite FTS5) and live static code validation (luxcheck / luxlint) for Lux9, flux9, lumen9, pureC, and AWS workflows.
Designed to keep IDE context windows small in Cursor, JetBrains IntelliJ, and VS Code, while also giving local Ollama models full access to repository documentation and compiler checks.

Features

• Low-Token Markdown RAG: Splits Markdown docs on ## and ### headings and caps chunks at 2,000 characters to prevent IDE token bloat.
• Project-Scoped Search: Filter queries across lux, flux9, lumen9, pureC, and aws.
• Live Static Validation: Wraps luxcheck and luxlint so AI assistants catch syntax errors, unused variables, and the 256-identifier chunk limit before returning code.
• Streamable HTTP Transport: Single endpoint (http://127.0.0.1:8000/mcp) compatible with Cursor, IntelliJ, VS Code, and local Python/Ollama agents.
• Hot Re-indexing: Refresh knowledge.db on the fly via POST /reindex without restarting the server.

Quick Start


1. Install Dependencies

bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
Use code with caution.

2. Sync Documentation

Set REPO_ROOT to the parent directory containing your cloned repositories (lux, flux9, lumen9, pureC), then run sync_docs.sh:
bash
export REPO_ROOT="$HOME/src"
chmod +x sync_docs.sh
./sync_docs.sh
Use code with caution.

3. Configure Lux Binaries & Start Server

Point LUXCHECK_BIN and LUXLINT_BIN to your compiled POSIX binaries:
bash
export LUXCHECK_BIN="$HOME/src/lux/posix/luxcheck"
export LUXLINT_BIN="$HOME/src/lux/posix/luxlint"

uvicorn server:app --host 127.0.0.1 --port 8000
Use code with caution.
To rebuild the SQLite FTS5 index after editing Markdown notes in docs/aws/:
bash
curl -X POST http://127.0.0.1:8000/reindex
Use code with caution.

Client Setup


Cursor & VS Code

Add to .cursor/mcp.json (or ~/.cursor/mcp.json):
json
{
  "mcpServers": {
    "lux9-devops-knowledge": {
      "url": "http://127.0.0.1:8000/mcp"
    }
  }
}
Use code with caution.

JetBrains IntelliJ

1. Open Settings → Tools → AI Assistant → Model Context Protocol (MCP).
2. Click + (Add) and choose HTTP.
3. Set the URL to http://127.0.0.1:8000/mcp.

Local Ollama

Run the included tool-calling bridge against a local coding model (e.g., qwen2.5-coder:14b):
bash
python3 ollama_agent.py "Write a Lux script that lists S3 objects with an STS token and validate it."
Use code with caution.

Exposed MCP Tools


Tool	Description
search_docs(query, project, limit)
	Full-text search over chunked Markdown guides. Optional project filter (lux, flux9, lumen9, pureC, aws).
list_knowledge_topics()
	Lists all indexed projects and Markdown filenames.
check_lux_syntax(code)
	Validates .lux syntax and 256-identifier chunk limits via luxcheck.
lint_lux_code(code)
	Checks for unused variables, unreachable code, duplicate functions, and shadowed globals via luxlint.


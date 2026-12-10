Lux9 & AWS Knowledge MCP Server — Project Plan


Overview

A lightweight FastAPI + FastMCP server designed to serve low-token Markdown RAG chunks and live code validation for Lux9, flux9, lumen9, pureC, and AWS workflows. Built to run locally across Cursor, JetBrains IntelliJ, VS Code, and Ollama.

Goals

• Token Efficiency: Chunk Markdown guides by section (##/###) and cap output sizes so IDE agents (Cursor, IntelliJ, VS Code) never blow up context budgets.
• Live Code Verification: Expose luxcheck and luxlint via MCP so AI assistants can self-correct .lux syntax, identifier-slot limits (256 slots/chunk), and unused variables.
• Multi-Repo & AWS Ready: Isolate knowledge by project tag (lux, flux9, lumen9, pureC, aws) to keep personal C/Plan 9 work clean from work-related AWS scripts.

Repository Structure

Hide Code
Download diagram SVG
ASCII
lux-mcp-server/
├── PLAN.md               # This architecture & implementation roadmap
├── README.md             # Setup, client configs, and usage instructions
├── requirements.txt      # fastapi, uvicorn, fastmcp
├── server.py             # FastAPI + FastMCP application & tools
├── indexer.py            # Markdown chunker & SQLite FTS5 builder
├── sync_docs.sh          # Symlinks .md files from local repos into ./docs
├── knowledge.db          # Auto-generated SQLite FTS5 index (gitignored)
└── docs/                 # Knowledge base organized by domain
    ├── lux/              # Symlinks: README.md, SPEC.md, AWS_API_GUIDE.md, etc.
    ├── flux9/            # Symlinks: README.md, PLAN.md
    ├── lumen9/           # Symlinks: README.md
    ├── pureC/            # Symlinks: README.md, AGENTS.md
    └── aws/              # Custom Markdown notes (STS, S3, Lambda/Mangum)
Use code with caution.

Implementation Phases


Phase 1: Core RAG & FastMCP Server

• Create indexer.py using Python's built-in sqlite3 with FTS5 full-text search (zero vector DB overhead).
• Split Markdown documents on ## and ### headers, capping chunks at 2,000 characters.
• Expose search_docs(query, project, limit=3) and list_knowledge_topics() via FastMCP.
• Mount FastMCP onto FastAPI at /mcp using Streamable HTTP (http://127.0.0.1:8000/mcp).

Phase 2: Live Lux Validation Tools (luxcheck & luxlint)

Add subprocess wrappers in server.py that write snippets to a secure temporary .lux file and run your compiled binaries:
• check_lux_syntax(code: str): Runs luxcheck to catch syntax errors and the 256-identifier-slot chunk limit.
• lint_lux_code(code: str): Runs luxlint to flag unused variables, unreachable code, duplicate functions, and shadowed globals (parsing exit codes 0, 1, 64, 65).
• Optional safety: Never execute lux directly on untrusted LLM output; restrict MCP tools strictly to static analysis (luxcheck / luxlint).

Phase 3: Knowledge Base Sync & AWS Playbooks

• Write sync_docs.sh to symlink docs from ~/src/lux, ~/src/flux9, ~/src/lumen9, and ~/src/pureC.
• Add a /reindex POST endpoint in FastAPI so you can refresh knowledge.db after editing Markdown files without restarting the server.
• Create docs/aws/ guides covering:
	• s3GetObject / s3PutObject / s3ListObjects with STS temporary tokens.
	• Serverless deployments using lib/mangum.lux and lambda/bootstrap.
	• DogStatsD metrics (statsdSend) for ECS/container monitoring.

Phase 4: Client Integration

• Cursor / VS Code: Configure Streamable HTTP MCP pointing to http://127.0.0.1:8000/mcp.
• JetBrains IntelliJ: Register http://127.0.0.1:8000/mcp under Settings → Tools → AI Assistant → Model Context Protocol.
• Ollama: Connect via Open WebUI or a lightweight local Python agent loop using qwen2.5-coder:14b.

Next Steps

1. Initialize the lux-mcp-server Git repository and add .gitignore (knowledge.db, __pycache__/, .venv/).
2. Implement indexer.py and server.py with search_docs, check_lux_syntax, and lint_lux_code.
3. Run sync_docs.sh and verify FTS5 search queries against AWS_API_GUIDE.md and SPEC.md.



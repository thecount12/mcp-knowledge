import os
import re
import sqlite3
from pathlib import Path
from fastapi import FastAPI
from fastmcp import FastMCP

# 1. Initialize FastMCP and FastAPI
mcp = FastMCP("Lux9-DevOps-Knowledge")
app = FastAPI(title="Lux9 & AWS MCP Server")

DB_PATH = "knowledge.db"
DOCS_DIR = Path("./docs")  # Symlink or copy your repo .md files here

def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("DROP TABLE IF EXISTS chunks")
    conn.execute("""
        CREATE VIRTUAL TABLE chunks USING fts5(
            project, source, heading, content
        )
    """)
    
    DOCS_DIR.mkdir(exist_ok=True)
    for md_file in DOCS_DIR.rglob("*.md"):
        # Expects folders like docs/lux/README.md or docs/aws/AWS_API_GUIDE.md
        project = md_file.parent.name if md_file.parent != DOCS_DIR else "general"
        text = md_file.read_text(encoding="utf-8", errors="ignore")
        
        # Split by H2/H3 headers to keep chunks small and token-efficient
        sections = re.split(r'(?m)^(#{2,3}\s+.*)$', text)
        current_heading = "Overview"
        
        for part in sections:
            part = part.strip()
            if not part:
                continue
            if part.startswith("#"):
                current_heading = part.lstrip("#").strip()
            else:
                # Cap individual chunk size to protect IDE token budgets
                conn.execute(
                    "INSERT INTO chunks (project, source, heading, content) VALUES (?, ?, ?, ?)",
                    (project, md_file.name, current_heading, part[:2500])
                )
    conn.commit()
    conn.close()

@mcp.tool()
def search_docs(query: str, project: str = "", limit: int = 3) -> str:
    """
    Search Markdown docs for Lux9, flux9, lumen9, pureC, or AWS examples.
    Optional project filter: 'lux', 'flux9', 'lumen9', 'pureC', 'aws'.
    """
    conn = sqlite3.connect(DB_PATH)
    # Sanitize query for FTS5
    clean_query = " OR ".join(re.findall(r'\w+', query))
    if not clean_query:
        return "No valid search terms provided."

    if project:
        sql = """
            SELECT project, source, heading, content FROM chunks 
            WHERE chunks MATCH ? AND project = ? 
            ORDER BY rank LIMIT ?
        """
        rows = conn.execute(sql, (clean_query, project, limit)).fetchall()
    else:
        sql = """
            SELECT project, source, heading, content FROM chunks 
            WHERE chunks MATCH ? 
            ORDER BY rank LIMIT ?
        """
        rows = conn.execute(sql, (clean_query, limit)).fetchall()
    conn.close()

    if not rows:
        return f"No documentation found for '{query}'."

    results = []
    for proj, src, head, body in rows:
        results.append(f"[{proj}/{src} -> {head}]\n{body}")
    return "\n\n---\n\n".join(results)

@mcp.tool()
def list_knowledge_topics() -> str:
    """List available projects and indexed Markdown files to minimize blind searches."""
    conn = sqlite3.connect(DB_PATH)
    rows = conn.execute("SELECT DISTINCT project, source FROM chunks ORDER BY project, source").fetchall()
    conn.close()
    return "\n".join([f"- {p}: {s}" for p, s in rows])

# Initialize index on startup and mount MCP transport
init_db()
app.mount("/mcp", mcp.http_app())



import re
import sqlite3
from pathlib import Path
DB_PATH = "knowledge.db"
DOCS_DIR = Path("./docs")
MAX_CHUNK_CHARS = 2000
def build_index(db_path: str = DB_PATH, docs_dir: Path = DOCS_DIR) -> int:
"""Walks ./docs, chunks Markdown by H2/H3 headers, and rebuilds SQLite FTS5."""
conn = sqlite3.connect(db_path)
conn.execute("DROP TABLE IF EXISTS chunks")
conn.execute("""
CREATE VIRTUAL TABLE chunks USING fts5(
project, source, heading, content
)
""")
docs_dir.mkdir(exist_ok=True)
chunk_count = 0
for md_file in sorted(docs_dir.rglob("*.md")):
project = md_file.parent.name if md_file.parent != docs_dir else "general"
text = md_file.read_text(encoding="utf-8", errors="ignore")

Split on H2 (##) or H3 (###) headers while keeping header titles

sections = re.split(r"(?m)^(#{2,3}\s+.*)$", text)
current_heading = "Overview"
for part in sections:
part = part.strip()
if not part:
continue
if part.startswith("#"):
current_heading = part.lstrip("#").strip()
else:
# Sub-chunk large sections on double newlines to stay token-safe
if len(part) <= MAX_CHUNK_CHARS:
sub_chunks = [part]
else:
sub_chunks = [
part[i : i + MAX_CHUNK_CHARS]
for i in range(0, len(part), MAX_CHUNK_CHARS)
]
        for idx, chunk in enumerate(sub_chunks):
            heading_label = (
                current_heading
                if idx == 0
                else f"{current_heading} (part {idx + 1})"
            )
            conn.execute(
                "INSERT INTO chunks (project, source, heading, content) VALUES (?, ?, ?, ?)",
                (project, md_file.name, heading_label, chunk),
            )
            chunk_count += 1
conn.commit()
conn.close()
return chunk_count
if name == "main":
count = build_index()
print(f"Indexed {count} Markdown chunks into {DB_PATH}.")



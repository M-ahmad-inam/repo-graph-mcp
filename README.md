# RepoGraph MCP

A local-first Model Context Protocol (MCP) server that maps Python codebase architecture and persists engineering decisions. It combines an AST-based dependency graph with a lightweight SQLite memory store so AI coding assistants (like GitHub Copilot in VS Code) can understand repository structure, analyze change impact, and recall architectural context across sessions.

---

## Features

- **AST Dependency Mapping:** Parses Python files using the built-in `ast` module and builds a directed graph (`networkx`) of files, functions, classes, and import/call relationships.
- **Change Impact Analysis:** Traces upstream and downstream dependencies before you refactor a file or symbol.
- **Persistent Developer Memory:** Stores architectural notes, trade-offs, and design rationale in a local `.repograph.db` SQLite database (`MemoryStore`) that stays with your repository.
- **Local-First & Zero Cloud Overhead:** Runs entirely locally over `stdio` with no external API keys or vector database setup required.

---

## Exposed MCP Tools

| Tool | Description |
| :--- | :--- |
| `get_repo_architecture` | Scans the repository and returns a high-level summary of modules, key symbols, and dependency relationships. |
| `analyze_change_impact` | Identifies which files and symbols depend on a target file or symbol to highlight potential breaking changes. |
| `remember_decision` | Saves an architectural decision, constraint, or note into `.repograph.db` via `MemoryStore`. |
| `recall_decisions` | Queries stored engineering decisions from `.repograph.db` to restore context in future sessions. |

---

## Project Structure

```text
repo-graph-mcp/
├── server.py          # MCP server entry point & tool definitions (stdio)
├── graph_builder.py   # AST parser & NetworkX dependency graph builder
├── memory_store.py    # SQLite persistence layer (.repograph.db)
├── requirements.txt   # Project dependencies (mcp, networkx)
└── README.md
```

---

## Installation

1. **Clone the repository:**
   ```bash
   git clone [https://github.com/M-ahmad-inam/repo-graph-mcp.git](https://github.com/M-ahmad-inam/repo-graph-mcp.git)
   cd repo-graph-mcp
   ```

2. **Create a virtual environment and install dependencies:**
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```

---

## VS Code MCP Configuration

Add the server to your VS Code MCP configuration (`.vscode/mcp.json` or User `settings.json`):

```json
{
  "servers": {
    "repo-graph": {
      "command": "/absolute/path/to/repo-graph-mcp/.venv/bin/python",
      "args": ["/absolute/path/to/repo-graph-mcp/server.py"]
    }
  }
}
```

> **Windows users:** Point `"command"` to `C:\\path\\to\\repo-graph-mcp\\.venv\\Scripts\\python.exe`.

---

## Usage Examples

Once connected in VS Code Chat (Agent mode), prompt your assistant naturally:

- *"Map out the architecture of this repository."* → Triggers `get_repo_architecture`
- *"What breaks if I modify `MemoryStore` in `memory_store.py`?"* → Triggers `analyze_change_impact`
- *"Remember that we chose SQLite over ChromaDB to keep the memory engine zero-dependency and portable."* → Triggers `remember_decision`
- *"What architectural decisions have we recorded so far?"* → Triggers `recall_decisions`

---

## License

MIT

# RepoGraph MCP

A local-first Model Context Protocol (MCP) server that maps Python codebase architecture and persists engineering decisions. It combines an AST-based dependency graph with a lightweight SQLite memory store so AI coding assistants can understand repository structure, analyze change impact, and recall architectural context across sessions.

## Features

- **AST dependency mapping:** Parses Python files using the built-in `ast` module and builds a directed `networkx` graph of files, functions, classes, and import/call relationships.
- **Change impact analysis:** Traces dependencies before refactoring a file or symbol.
- **Persistent developer memory:** Stores architectural notes, trade-offs, and design rationale in a local `.repograph.db` SQLite database.
- **Local-first:** Runs locally over stdio with no external API keys or vector database.

## Exposed MCP tools

| Tool | Arguments | Description |
| :--- | :--- | :--- |
| `get_repo_architecture` | `repo_path="."` | Summarizes files, functions, classes, and import edges. |
| `analyze_change_impact` | `target`, `repo_path="."` | Finds files or symbols that depend on a target. |
| `remember_decision` | `symbol`, `note`, `repo_path="."` | Saves an architectural note associated with a file or symbol. |
| `recall_decisions` | `symbol=None`, `limit=20`, `repo_path="."` | Retrieves notes for a symbol or recent notes across the repository. |

## Project structure

```text
repo-graph-mcp/
├── .gitignore
├── .vscode/
│   └── mcp.json
├── LICENSE
├── README.md
├── requirements.txt
├── src/
│   ├── graph_builder.py
│   ├── mcp_server.py
│   └── memory_store.py
└── tests/
    ├── test_graph_builder.py
    ├── test_memory_store.py
    └── test_mcp_server.py
```

## Tests

Run the standard-library test suite from the repository root:

```bash
python -m unittest discover
```

The tests cover graph construction and impact analysis, MemoryStore persistence and temporary-directory cleanup, and invocation of the registered MCP memory tools.

## Installation

1. Clone the repository and enter its directory:

   ```bash
   git clone https://github.com/M-ahmad-inam/repo-graph-mcp.git
   cd repo-graph-mcp
   ```

2. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   ```

   On macOS/Linux:

   ```bash
   source .venv/bin/activate
   ```

   On Windows PowerShell:

   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```

3. Install the dependencies:

   ```bash
   python -m pip install -r requirements.txt
   ```

## VS Code MCP configuration

The checked-in configuration is `.vscode/mcp.json`. Update its `command` and `args` paths for your checkout and platform. The server is the Python script `src/mcp_server.py`; its only process argument is that script path, and it communicates over stdio.

Example for macOS/Linux:

```json
{
  "servers": {
    "repograph": {
      "command": "/absolute/path/to/repo-graph-mcp/.venv/bin/python",
      "args": ["/absolute/path/to/repo-graph-mcp/src/mcp_server.py"]
    }
  }
}
```

On Windows, use the virtual environment interpreter at `C:\\path\\to\\repo-graph-mcp\\.venv\\Scripts\\python.exe` and the script at `C:\\path\\to\\repo-graph-mcp\\src\\mcp_server.py`.

## Usage examples

Once connected in VS Code Chat (Agent mode), ask your assistant to:

- Map the architecture of the repository using `get_repo_architecture`.
- Analyze the impact of changing `MemoryStore` in `src/memory_store.py` using `analyze_change_impact`.
- Save an architectural decision with `remember_decision`.
- Recall recorded decisions with `recall_decisions`.

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE).

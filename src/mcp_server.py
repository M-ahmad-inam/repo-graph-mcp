import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from mcp.server.mcpserver import MCPServer
from graph_builder import RepoGraphBuilder
from memory_store import MemoryStore

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("repograph-mcp")

mcp = MCPServer("RepoGraph Memory Engine")


@mcp.tool()
def get_repo_architecture(repo_path: str = ".") -> dict:
    """Scan a repository and return a summary of files, functions, classes, and import edges."""
    builder = RepoGraphBuilder(repo_path)
    g = builder.build()
    files = [n for n, d in g.nodes(data=True) if d.get("type") == "file"]
    symbols = [n for n, d in g.nodes(data=True) if d.get("type") in {"function", "class"}]
    return {
        "total_files": len(files),
        "total_symbols": len(symbols),
        "total_edges": g.number_of_edges(),
        "files": files[:50],
    }


@mcp.tool()
def analyze_change_impact(target: str, repo_path: str = ".") -> dict:
    """Find every file or symbol that depends on a target file/module before refactoring it."""
    builder = RepoGraphBuilder(repo_path)
    builder.build()
    return builder.impact_analysis(target)


@mcp.tool()
def remember_decision(symbol: str, note: str, repo_path: str = ".") -> dict:
    """Persist an architectural note, design rationale, or gotcha tied to a file or symbol."""
    store = MemoryStore(repo_path)
    return store.remember(symbol, note)


@mcp.tool()
def recall_decisions(symbol: str | None = None, limit: int = 20, repo_path: str = ".") -> list[dict]:
    """Recall stored architectural notes for a specific file/symbol, or recent notes across the repo."""
    store = MemoryStore(repo_path)
    return store.recall(symbol=symbol, limit=limit)


if __name__ == "__main__":
    logger.info("Starting RepoGraph MCP server over stdio...")
    mcp.run(transport="stdio")

import ast
from pathlib import Path
import networkx as nx


class RepoGraphBuilder:
    def __init__(self, root_dir: str):
        self.root = Path(root_dir).resolve()
        self.graph = nx.DiGraph()

    def build(self) -> nx.DiGraph:
        for py_file in self.root.rglob("*.py"):
            if any(part in {".venv", "venv", "__pycache__", ".git"} for part in py_file.parts):
                continue
            self._parse_file(py_file)
        return self.graph

    def _parse_file(self, file_path: Path):
        rel_path = str(file_path.relative_to(self.root)).replace("\\", "/")
        self.graph.add_node(rel_path, type="file")

        try:
            source = file_path.read_text(encoding="utf-8-sig")
            tree = ast.parse(source, filename=rel_path)
        except Exception:
            return

        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    self.graph.add_edge(rel_path, alias.name, relation="imports")
            elif isinstance(node, ast.ImportFrom) and node.module:
                self.graph.add_edge(rel_path, node.module, relation="imports")
            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                symbol = f"{rel_path}::{node.name}"
                self.graph.add_node(symbol, type="function", line=node.lineno)
                self.graph.add_edge(rel_path, symbol, relation="defines")
            elif isinstance(node, ast.ClassDef):
                symbol = f"{rel_path}::{node.name}"
                self.graph.add_node(symbol, type="class", line=node.lineno)
                self.graph.add_edge(rel_path, symbol, relation="defines")

    def impact_analysis(self, target_module_or_file: str) -> dict:
        if target_module_or_file not in self.graph:
            return {"error": f"Node '{target_module_or_file}' not found in graph."}
        dependents = list(nx.ancestors(self.graph, target_module_or_file))
        dependencies = list(nx.descendants(self.graph, target_module_or_file))
        return {
            "target": target_module_or_file,
            "direct_and_transitive_dependents": dependents,
            "dependencies": dependencies,
        }

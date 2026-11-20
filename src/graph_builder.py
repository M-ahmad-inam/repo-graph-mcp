import ast
from pathlib import Path
import networkx as nx


class RepoGraphBuilder:
    def __init__(self, root_dir: str = "."):
        self.root = Path(root_dir).resolve()
        self.graph = nx.DiGraph()
        self._module_to_file: dict[str, str] = {}

    def _index_local_modules(self, py_files: list[Path]) -> None:
        self._module_to_file.clear()
        for py_file in py_files:
            rel_path = str(py_file.relative_to(self.root)).replace("\\", "/")
            no_ext = rel_path[:-3] if rel_path.endswith(".py") else rel_path
            parts = [p for p in no_ext.split("/") if p]
            if parts and parts[-1] == "__init__":
                parts = parts[:-1]
            if not parts:
                continue
            full_mod = ".".join(parts)
            self._module_to_file[full_mod] = rel_path
            self._module_to_file[parts[-1]] = rel_path

    def _resolve_import_target(self, module_name: str | None) -> str:
        if not module_name:
            return ""
        if module_name in self._module_to_file:
            return self._module_to_file[module_name]
        leaf = module_name.split(".")[-1]
        return self._module_to_file.get(leaf, module_name)

    def build(self) -> nx.DiGraph:
        self.graph.clear()
        skip_dirs = {".venv", "venv", ".git", "__pycache__", ".pytest_cache", "node_modules"}
        py_files = [
            p for p in self.root.rglob("*.py")
            if not any(part in skip_dirs for part in p.parts)
        ]
        self._index_local_modules(py_files)
        for py_file in py_files:
            self._parse_file(py_file)
        return self.graph

    def _parse_file(self, file_path: Path) -> None:
        rel_path = str(file_path.relative_to(self.root)).replace("\\", "/")
        self.graph.add_node(rel_path, type="file")
        try:
            source = file_path.read_text(encoding="utf-8-sig")
            tree = ast.parse(source, filename=rel_path)
        except Exception:
            return

        current_scope = rel_path

        class Visitor(ast.NodeVisitor):
            def __init__(self, outer: "RepoGraphBuilder"):
                self.outer = outer
                self.scope = rel_path

            def visit_Import(self, node: ast.Import) -> None:
                for alias in node.names:
                    target = self.outer._resolve_import_target(alias.name)
                    if target and target != rel_path:
                        self.outer.graph.add_edge(rel_path, target, relation="imports")
                self.generic_visit(node)

            def visit_ImportFrom(self, node: ast.ImportFrom) -> None:
                if node.module:
                    target = self.outer._resolve_import_target(node.module)
                    if target and target != rel_path:
                        self.outer.graph.add_edge(rel_path, target, relation="imports")
                self.generic_visit(node)

            def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
                symbol = f"{rel_path}::{node.name}"
                self.outer.graph.add_node(symbol, type="function", line=node.lineno)
                self.outer.graph.add_edge(rel_path, symbol, relation="defines")
                prev_scope = self.scope
                self.scope = symbol
                self.generic_visit(node)
                self.scope = prev_scope

            def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
                symbol = f"{rel_path}::{node.name}"
                self.outer.graph.add_node(symbol, type="function", line=node.lineno)
                self.outer.graph.add_edge(rel_path, symbol, relation="defines")
                prev_scope = self.scope
                self.scope = symbol
                self.generic_visit(node)
                self.scope = prev_scope

            def visit_ClassDef(self, node: ast.ClassDef) -> None:
                symbol = f"{rel_path}::{node.name}"
                self.outer.graph.add_node(symbol, type="class", line=node.lineno)
                self.outer.graph.add_edge(rel_path, symbol, relation="defines")
                prev_scope = self.scope
                self.scope = symbol
                self.generic_visit(node)
                self.scope = prev_scope

            def visit_Call(self, node: ast.Call) -> None:
                callee_name = None
                if isinstance(node.func, ast.Name):
                    callee_name = node.func.id
                elif isinstance(node.func, ast.Attribute):
                    callee_name = node.func.attr
                if callee_name and self.scope != rel_path:
                    self.outer.graph.add_edge(self.scope, callee_name, relation="calls")
                self.generic_visit(node)

        Visitor(self).visit(tree)

    def impact_analysis(self, target_module_or_file: str) -> dict:
        if target_module_or_file not in self.graph:
            return {"error": f"Node '{target_module_or_file}' not found in graph."}
        dependents = sorted(nx.ancestors(self.graph, target_module_or_file))
        dependencies = sorted(nx.descendants(self.graph, target_module_or_file))
        return {
            "target": target_module_or_file,
            "direct_and_transitive_dependents": dependents,
            "dependencies": dependencies,
        }

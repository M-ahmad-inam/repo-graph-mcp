import tempfile
import unittest
from pathlib import Path

from src.graph_builder import RepoGraphBuilder


class RepoGraphBuilderTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_build_records_files_symbols_and_local_imports(self):
        (self.root / "app.py").write_text(
            "from helpers import greet\n\nclass App:\n    def run(self):\n        greet()\n",
            encoding="utf-8",
        )
        (self.root / "helpers.py").write_text(
            "def greet():\n    return 'hello'\n",
            encoding="utf-8",
        )

        graph = RepoGraphBuilder(str(self.root)).build()

        self.assertEqual(graph.nodes["app.py"]["type"], "file")
        self.assertEqual(graph.nodes["app.py::App"]["type"], "class")
        self.assertEqual(graph.nodes["app.py::run"]["type"], "function")
        self.assertEqual(
            graph.edges["app.py", "helpers.py"]["relation"],
            "imports",
        )
        self.assertTrue(graph.has_edge("app.py", "app.py::App"))
        self.assertTrue(graph.has_edge("app.py", "app.py::run"))

    def test_impact_analysis_returns_transitive_dependents(self):
        (self.root / "entry.py").write_text("import middle\n", encoding="utf-8")
        (self.root / "middle.py").write_text("import core\n", encoding="utf-8")
        (self.root / "core.py").write_text("VALUE = 1\n", encoding="utf-8")
        builder = RepoGraphBuilder(str(self.root))
        builder.build()

        impact = builder.impact_analysis("core.py")

        self.assertEqual(
            impact["direct_and_transitive_dependents"],
            ["entry.py", "middle.py"],
        )


if __name__ == "__main__":
    unittest.main()

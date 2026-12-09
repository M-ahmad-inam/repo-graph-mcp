import json
import tempfile
import unittest

from src import mcp_server


class MCPServerTests(unittest.IsolatedAsyncioTestCase):
    async def test_memory_tools_are_invokable_through_mcp_server(self):
        with tempfile.TemporaryDirectory() as repo_path:
            saved = await mcp_server.mcp.call_tool(
                "remember_decision",
                {
                    "symbol": "module.py",
                    "note": "Use a bounded graph traversal",
                    "repo_path": repo_path,
                },
            )
            recalled = await mcp_server.mcp.call_tool(
                "recall_decisions",
                {"symbol": "module.py", "repo_path": repo_path},
            )

        self.assertFalse(saved.is_error)
        self.assertFalse(recalled.is_error)
        self.assertEqual(json.loads(saved.content[0].text)["symbol"], "module.py")
        self.assertEqual(
            recalled.structured_content["result"][0]["note"],
            "Use a bounded graph traversal",
        )


if __name__ == "__main__":
    unittest.main()

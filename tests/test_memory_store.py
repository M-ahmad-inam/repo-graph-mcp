import tempfile
import unittest
from pathlib import Path

from src.memory_store import MemoryStore


class MemoryStoreTests(unittest.TestCase):
    def test_remembered_decisions_persist_between_store_instances(self):
        with tempfile.TemporaryDirectory() as repo_path:
            with MemoryStore(repo_path) as store:
                saved = store.remember("module.py", "Keep parsing deterministic")
            with self.assertRaisesRegex(RuntimeError, "MemoryStore is closed"):
                store.recall()

            with MemoryStore(repo_path) as store:
                recalled = store.recall(symbol="module.py")

        self.assertEqual(len(recalled), 1)
        self.assertEqual(recalled[0]["id"], saved["id"])
        self.assertEqual(recalled[0]["note"], "Keep parsing deterministic")

    def test_closed_store_rejects_operations(self):
        with tempfile.TemporaryDirectory() as repo_path:
            store = MemoryStore(repo_path)
            store.close()
            store.close()

            with self.assertRaisesRegex(RuntimeError, "MemoryStore is closed"):
                store.recall()
            with self.assertRaisesRegex(RuntimeError, "MemoryStore is closed"):
                store.remember("module.py", "note")
            with self.assertRaisesRegex(RuntimeError, "MemoryStore is closed"):
                store.__enter__()

    def test_temporary_directory_can_be_removed_after_operations(self):
        with tempfile.TemporaryDirectory() as repo_path:
            store = MemoryStore(repo_path)
            store.remember("module.py", "No connection should remain open")
            self.assertEqual(len(store.recall()), 1)
            database_path = Path(repo_path) / ".repograph.db"
            self.assertTrue(database_path.exists())

        self.assertFalse(Path(repo_path).exists())
        store.close()


if __name__ == "__main__":
    unittest.main()

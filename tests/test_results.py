import json
import unittest
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory

from farm.products import Product
from farm.results import save_result


class ResultsTestCase(unittest.TestCase):
    def setUp(self) -> None:
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "results" / "results.json"

    def save_session(self, player: str) -> None:
        save_result(
            player=player,
            difficulty="normal",
            duration_seconds=42.5,
            revenue=30,
            balance=330,
            sold_products={Product.EGG: 3},
            farm_state={"animals": {"chicken": 1}},
            path=self.path,
        )

    def test_creates_history_with_session_fields(self) -> None:
        self.save_session("Анна")

        history = json.loads(self.path.read_text(encoding="utf-8"))
        self.assertEqual(len(history), 1)
        result = history[0]
        finished_at = datetime.fromisoformat(result.pop("finished_at"))
        self.assertIsNotNone(finished_at.utcoffset())
        self.assertEqual(result, {
            "player": "Анна",
            "difficulty": "normal",
            "duration_seconds": 42.5,
            "revenue": 30,
            "balance": 330,
            "sold_products": {"egg": 3},
            "farm_state": {"animals": {"chicken": 1}},
        })

    def test_appends_to_history_without_changing_previous_entry(self) -> None:
        self.save_session("Anna")
        previous = json.loads(self.path.read_text(encoding="utf-8"))

        self.save_session("Alex")

        history = json.loads(self.path.read_text(encoding="utf-8"))
        self.assertEqual(len(history), 2)
        self.assertEqual(history[0], previous[0])
        self.assertEqual(history[1]["player"], "Alex")

    def test_saves_first_session_to_empty_file(self) -> None:
        self.path.parent.mkdir()
        self.path.touch()

        self.save_session("Alex")

        history = json.loads(self.path.read_text(encoding="utf-8"))
        self.assertEqual(len(history), 1)
        self.assertEqual(history[0]["player"], "Alex")

from __future__ import annotations

import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class CustomerServiceStatusTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.home = (ROOT / "index.html").read_text(encoding="utf-8")

    def test_homepage_names_8_west_it_as_the_first_real_user(self) -> None:
        self.assertIn(
            "8 West IT is the managed service provider behind 8 West IT 365",
            self.home,
        )
        self.assertIn("We use the live tools in our own operation", self.home)

    def test_safeharbor_status_does_not_call_live_work_future_work(self) -> None:
        self.assertNotIn("Versioned service goals are the next release step", self.home)
        self.assertNotIn("Safeharbor is being extended to keep the ticket", self.home)
        self.assertIn("Every new ticket keeps the exact version of its response promise", self.home)
        self.assertIn(
            "it stays pending until an owner or admin approves it",
            self.home,
        )


if __name__ == "__main__":
    unittest.main()

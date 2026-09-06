from __future__ import annotations

import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class CustomerServiceStatusTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.product = (ROOT / "8-west-it-365" / "index.html").read_text(
            encoding="utf-8"
        )

    def test_product_page_names_8_west_it_as_the_first_real_user(self) -> None:
        self.assertIn(
            "8 West IT is the managed service provider behind 8 West IT 365",
            self.product,
        )
        self.assertIn("We use the live tools in our own operation", self.product)

    def test_safeharbor_status_does_not_call_live_work_future_work(self) -> None:
        self.assertNotIn(
            "Versioned service goals are the next release step",
            self.product,
        )
        self.assertNotIn(
            "Safeharbor is being extended to keep the ticket",
            self.product,
        )
        self.assertIn(
            "Every new ticket keeps the exact version of its response promise",
            self.product,
        )
        self.assertIn(
            "recorded time stays pending until an owner or admin approves it",
            self.product,
        )


if __name__ == "__main__":
    unittest.main()

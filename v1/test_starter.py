import json
import subprocess
import sys
import unittest
from pathlib import Path

from starter import solve


ROOT = Path(__file__).resolve().parents[1]
STARTER = ROOT / "v1" / "starter.py"
SAMPLE = ROOT / "sample_v1.json"


class SolveTests(unittest.TestCase):
    def test_discount_threshold_and_floor(self):
        self.assertEqual(
            solve({"id": "below", "subtotal": 420000, "shipping": 125}),
            {
                "id": "below",
                "automatic_discount": 0,
                "voucher_discount": 0,
                "shipping": 125,
                "total": 420125,
            },
        )
        self.assertEqual(
            solve({"id": "above", "subtotal": 420001, "shipping": 125}),
            {
                "id": "above",
                "automatic_discount": 37800,
                "voucher_discount": 0,
                "shipping": 125,
                "total": 382326,
            },
        )
        self.assertEqual(solve({"id": "floor", "subtotal": 420011, "shipping": 0})[
            "automatic_discount"
        ], 37800)

    def test_discount_cap_and_free_shipping_threshold(self):
        capped = solve({"id": "cap", "subtotal": 1_000_000, "shipping": 500})
        self.assertEqual(capped["automatic_discount"], 70000)
        self.assertEqual(capped["shipping"], 0)
        self.assertEqual(capped["total"], 930000)

        before_free_shipping = solve(
            {"id": "threshold-minus-one", "subtotal": 929999, "shipping": 500}
        )
        self.assertEqual(before_free_shipping["shipping"], 500)
        free_shipping = solve(
            {"id": "threshold", "subtotal": 930000, "shipping": 500}
        )
        self.assertEqual(free_shipping["shipping"], 0)

    def test_rejects_non_integer_or_out_of_range_amounts(self):
        invalid_values = [True, False, "1", None, 1.0, -1, 1_000_000_001]
        for field in ("subtotal", "shipping"):
            for value in invalid_values:
                order = {"id": "bad", "subtotal": 1, "shipping": 1}
                order[field] = value
                with self.subTest(field=field, value=value):
                    self.assertEqual(
                        solve(order),
                        {"id": "bad", "error": "INVALID_INPUT"},
                    )

    def test_extra_fields_are_ignored_and_input_is_not_mutated(self):
        order = {
            "id": "extra",
            "subtotal": 100,
            "shipping": 50,
            "voucher": 99_999,
        }
        original = order.copy()
        result = solve(order)
        self.assertEqual(order, original)
        self.assertEqual(result["voucher_discount"], 0)
        self.assertEqual(result["total"], 150)

    def test_duplicate_ids_are_invalid_without_stopping_other_orders(self):
        seen_ids = set()
        results = [
            solve({"id": "same", "subtotal": 10, "shipping": 20}, seen_ids),
            solve({"id": "same", "subtotal": 100, "shipping": 20}, seen_ids),
            solve({"id": "next", "subtotal": 10, "shipping": 20}, seen_ids),
        ]
        self.assertEqual(results[1], {"id": "same", "error": "INVALID_INPUT"})
        self.assertEqual(results[2]["total"], 30)

    def test_many_orders_1(self):
        seen_ids = set()
        orders = [
            {"id": f"order-{i}", "subtotal": 100, "shipping": 50} for i in range(1000)
        ]
        results = [solve(order, seen_ids) for order in orders]
        self.assertEqual(len(results), 1000)
        self.assertEqual(results[0]["total"], 150)
        self.assertEqual(results[-1]["total"], 150)
    def test_maximum_valid_amounts(self):
        max_subtotal = solve(
            {"id": "max-subtotal", "subtotal": 1_000_000_000, "shipping": 0}
        )
        self.assertEqual(max_subtotal["automatic_discount"], 70000)
        self.assertEqual(max_subtotal["shipping"], 0)
        self.assertEqual(max_subtotal["total"], 999_930_000)

        max_shipping = solve(
            {"id": "max-shipping", "subtotal": 0, "shipping": 1_000_000_000}
        )
        self.assertEqual(max_shipping["shipping"], 1_000_000_000)
        self.assertEqual(max_shipping["total"], 1_000_000_000)


class CommandLineTests(unittest.TestCase):
    def run_cli(self, args, stdin=None):
        return subprocess.run(
            [sys.executable, str(STARTER), *args],
            input=stdin,
            text=True,
            capture_output=True,
            check=True,
        )

    def test_reads_file_and_processes_every_sample_row(self):
        output = self.run_cli([str(SAMPLE)])
        results = json.loads(output.stdout)
        self.assertEqual(len(results), 4)
        self.assertEqual([result["id"] for result in results], ["S1", "S2", "S3", "S3"])
        self.assertEqual(results[0]["total"], 30000)
        self.assertEqual(results[2]["total"], 449999)
        self.assertEqual(results[3], {"id": "S3", "error": "INVALID_INPUT"})

    def test_reads_stdin_and_continues_after_invalid_order(self):
        orders = [
            {"id": "bad", "subtotal": True, "shipping": 20},
            {"id": "good", "subtotal": 10, "shipping": 20},
        ]
        output = self.run_cli([], json.dumps(orders))
        self.assertEqual(
            json.loads(output.stdout),
            [
                {"id": "bad", "error": "INVALID_INPUT"},
                {
                    "id": "good",
                    "automatic_discount": 0,
                    "voucher_discount": 0,
                    "shipping": 20,
                    "total": 30,
                },
            ],
        )


if __name__ == "__main__":
    unittest.main()

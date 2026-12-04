import importlib.util
import json
import subprocess
import sys
import unittest
from pathlib import Path

from starter import solve


ROOT = Path(__file__).resolve().parents[1]
STARTER = Path(__file__).resolve().with_name("starter.py")
SAMPLE = ROOT / "sample_v2.json"
V1_STARTER = ROOT / "v1" / "starter.py"

spec = importlib.util.spec_from_file_location("starter_v1", V1_STARTER)
starter_v1 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(starter_v1)


class SolveTests(unittest.TestCase):
    def test_discount_uses_eligible_not_subtotal(self):
        self.assertEqual(
            solve(
                {
                    "id": "eligible-below-threshold",
                    "subtotal": 930000,
                    "shipping": 500,
                    "eligible": 420000,
                }
            ),
            {
                "id": "eligible-below-threshold",
                "automatic_discount": 0,
                "voucher_discount": 0,
                "shipping": 0,
                "total": 930000,
            },
        )

        discounted = solve(
            {
                "id": "eligible-above-threshold",
                "subtotal": 600000,
                "shipping": 123,
                "eligible": 420001,
            }
        )
        self.assertEqual(discounted["automatic_discount"], 37800)
        self.assertEqual(discounted["shipping"], 123)
        self.assertEqual(discounted["total"], 562323)

    def test_discount_floor_and_cap_use_eligible(self):
        floored = solve(
            {
                "id": "floor",
                "subtotal": 500000,
                "shipping": 0,
                "eligible": 420011,
            }
        )
        self.assertEqual(floored["automatic_discount"], 37800)

        capped = solve(
            {
                "id": "cap",
                "subtotal": 1_000_000,
                "shipping": 500,
                "eligible": 1_000_000,
            }
        )
        self.assertEqual(capped["automatic_discount"], 70000)
        self.assertEqual(capped["shipping"], 0)
        self.assertEqual(capped["total"], 930000)

    def test_shipping_and_total_still_use_full_subtotal(self):
        order = solve(
            {
                "id": "full-subtotal",
                "subtotal": 929999,
                "shipping": 500,
                "eligible": 0,
            }
        )
        self.assertEqual(order["automatic_discount"], 0)
        self.assertEqual(order["shipping"], 500)
        self.assertEqual(order["total"], 930499)

        free_shipping = solve(
            {
                "id": "free-shipping",
                "subtotal": 930000,
                "shipping": 500,
                "eligible": 0,
            }
        )
        self.assertEqual(free_shipping["shipping"], 0)
        self.assertEqual(free_shipping["total"], 930000)

    def test_rejects_invalid_eligible_values(self):
        invalid_values = [
            True,
            False,
            "1",
            None,
            1.0,
            -1,
            101,
            1_000_000_001,
        ]
        for value in invalid_values:
            with self.subTest(eligible=value):
                result = solve(
                    {
                        "id": "bad-eligible",
                        "subtotal": 100,
                        "shipping": 0,
                        "eligible": value,
                    }
                )
                self.assertEqual(
                    result,
                    {"id": "bad-eligible", "error": "INVALID_INPUT"},
                )

        self.assertEqual(
            solve(
                {"id": "missing", "subtotal": 100, "shipping": 0}
            ),
            {"id": "missing", "error": "INVALID_INPUT"},
        )

    def test_matches_v1_when_eligible_equals_subtotal(self):
        orders = [
            {"id": "zero", "subtotal": 0, "shipping": 30000},
            {"id": "threshold", "subtotal": 420000, "shipping": 123},
            {"id": "discount", "subtotal": 420001, "shipping": 123},
            {"id": "cap", "subtotal": 777778, "shipping": 456},
            {"id": "free-shipping", "subtotal": 930000, "shipping": 500},
            {"id": "maximum", "subtotal": 1_000_000_000, "shipping": 0},
        ]
        for order in orders:
            with self.subTest(order_id=order["id"]):
                v1_result = starter_v1.solve(order)
                v2_result = solve({**order, "eligible": order["subtotal"]})
                self.assertEqual(v2_result, v1_result)


class CommandLineTests(unittest.TestCase):
    def run_cli(self, args, stdin=None):
        return subprocess.run(
            [sys.executable, str(STARTER), *args],
            input=stdin,
            text=True,
            capture_output=True,
            check=True,
        )

    def test_reads_v2_sample_file(self):
        output = self.run_cli([str(SAMPLE)])
        results = json.loads(output.stdout)
        self.assertEqual(
            results,
            [
                {
                    "id": "S1",
                    "automatic_discount": 0,
                    "voucher_discount": 0,
                    "shipping": 30000,
                    "total": 30000,
                },
                {
                    "id": "S2",
                    "automatic_discount": 0,
                    "voucher_discount": 0,
                    "shipping": 30000,
                    "total": 30001,
                },
                {
                    "id": "S3",
                    "automatic_discount": 0,
                    "voucher_discount": 0,
                    "shipping": 30000,
                    "total": 449999,
                },
            ],
        )

    def test_stdin_continues_after_invalid_eligible(self):
        orders = [
            {
                "id": "bad",
                "subtotal": 100,
                "shipping": 20,
                "eligible": 101,
            },
            {"id": "good", "subtotal": 10, "shipping": 20, "eligible": 10},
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

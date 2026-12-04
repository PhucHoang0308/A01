import argparse
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path


USD_TO_VND = 24_100
REQUIRED_COLUMNS = {"order_id", "customer_id", "status", "amount", "currency"}


def process_rows(rows):
    seen_order_ids = set()
    clean = []
    excluded = []

    for row_number, row in enumerate(rows, start=2):
        missing_columns = REQUIRED_COLUMNS.difference(row)
        if missing_columns:
            raise ValueError(
                f"CSV row {row_number} is missing columns: "
                f"{', '.join(sorted(missing_columns))}"
            )

        order_id = row["order_id"]
        if not order_id:
            raise ValueError(f"CSV row {row_number} has no order_id")

        if order_id in seen_order_ids:
            excluded.append(
                {"row": row_number, "order_id": order_id, "reason": "DUPLICATE"}
            )
            continue
        seen_order_ids.add(order_id)

        if row["status"] != "COMPLETED":
            excluded.append(
                {"row": row_number, "order_id": order_id, "reason": "STATUS"}
            )
            continue

        amount_text = row["amount"].strip()
        if not amount_text:
            excluded.append(
                {"row": row_number, "order_id": order_id, "reason": "MISSING_AMOUNT"}
            )
            continue

        try:
            amount = int(amount_text)
        except ValueError as exc:
            raise ValueError(
                f"CSV row {row_number} has a non-integer amount: {amount_text!r}"
            ) from exc

        if amount < 0:
            excluded.append(
                {"row": row_number, "order_id": order_id, "reason": "NEGATIVE_AMOUNT"}
            )
            continue

        currency = row["currency"]
        if currency not in ("VND", "USD"):
            excluded.append(
                {"row": row_number, "order_id": order_id, "reason": "CURRENCY"}
            )
            continue

        revenue_vnd = amount * USD_TO_VND if currency == "USD" else amount
        clean.append(
            {
                "order_id": order_id,
                "customer_id": row["customer_id"],
                "revenue_vnd": revenue_vnd,
            }
        )

    revenue_by_customer = defaultdict(int)
    for order in clean:
        revenue_by_customer[order["customer_id"]] += order["revenue_vnd"]

    summary = {
        "valid_orders": len(clean),
        "revenue_vnd": sum(order["revenue_vnd"] for order in clean),
        "revenue_by_customer": dict(sorted(revenue_by_customer.items())),
    }
    return clean, excluded, summary


def process_csv(input_path, output_dir):
    input_path = Path(input_path)
    output_dir = Path(output_dir)

    with input_path.open("r", newline="", encoding="utf-8-sig") as source:
        reader = csv.DictReader(source)
        if reader.fieldnames is None:
            raise ValueError("CSV input has no header row")
        missing_columns = REQUIRED_COLUMNS.difference(reader.fieldnames)
        if missing_columns:
            raise ValueError(
                f"CSV header is missing columns: {', '.join(sorted(missing_columns))}"
            )
        clean, excluded, summary = process_rows(reader)

    output_dir.mkdir(parents=True, exist_ok=True)
    with (output_dir / "clean.csv").open(
        "w", newline="", encoding="utf-8"
    ) as output:
        writer = csv.DictWriter(
            output, fieldnames=["order_id", "customer_id", "revenue_vnd"]
        )
        writer.writeheader()
        writer.writerows(clean)

    with (output_dir / "excluded.csv").open(
        "w", newline="", encoding="utf-8"
    ) as output:
        writer = csv.DictWriter(output, fieldnames=["row", "order_id", "reason"])
        writer.writeheader()
        writer.writerows(excluded)

    with (output_dir / "summary.json").open("w", encoding="utf-8") as output:
        json.dump(summary, output, ensure_ascii=False, indent=2)
        output.write("\n")

    return clean, excluded, summary


def main():
    parser = argparse.ArgumentParser(
        description="Lọc orders.csv và tạo clean.csv, excluded.csv, summary.json."
    )
    parser.add_argument(
        "input_csv",
        nargs="?",
        default="orders.csv",
        help="CSV đầu vào (mặc định: orders.csv).",
    )
    parser.add_argument(
        "--output-dir",
        default=".",
        help="Thư mục ghi ba tệp kết quả (mặc định: thư mục hiện tại).",
    )
    args = parser.parse_args()

    clean, excluded, summary = process_csv(args.input_csv, args.output_dir)
    exclusion_counts = Counter(row["reason"] for row in excluded)
    print(
        json.dumps(
            {
                "valid_orders": len(clean),
                "excluded_rows": len(excluded),
                "exclusions_by_reason": dict(sorted(exclusion_counts.items())),
                "revenue_vnd": summary["revenue_vnd"],
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()

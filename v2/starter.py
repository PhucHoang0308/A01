import argparse
import json
import sys


MAX_AMOUNT = 1_000_000_000
DISCOUNT_THRESHOLD = 420_000
FREE_SHIPPING_THRESHOLD = 930_000
DISCOUNT_CAP = 70_000


def _invalid(order_id):
    return {"id": order_id, "error": "INVALID_INPUT"}


def solve(order, seen_ids=None):
    if not isinstance(order, dict):
        return _invalid(None)

    order_id = order.get("id")
    if not isinstance(order_id, str):
        return _invalid(order_id)

    if seen_ids is not None:
        if order_id in seen_ids:
            return _invalid(order_id)
        seen_ids.add(order_id)

    subtotal = order.get("subtotal")
    shipping = order.get("shipping")
    eligible = order.get("eligible")
    if (
        type(subtotal) is not int
        or not 0 <= subtotal <= MAX_AMOUNT
        or type(shipping) is not int
        or not 0 <= shipping <= MAX_AMOUNT
        or type(eligible) is not int
        or not 0 <= eligible <= subtotal
    ):
        return _invalid(order_id)

    automatic_discount = 0
    if eligible > DISCOUNT_THRESHOLD:
        automatic_discount = min(eligible * 9 // 100, DISCOUNT_CAP)

    if subtotal >= FREE_SHIPPING_THRESHOLD:
        shipping = 0

    return {
        "id": order_id,
        "automatic_discount": automatic_discount,
        "voucher_discount": 0,
        "shipping": shipping,
        "total": subtotal - automatic_discount + shipping,
    }


def main():
    parser = argparse.ArgumentParser(
        description="Tính thanh toán các đơn hàng v2 từ một mảng JSON."
    )
    parser.add_argument(
        "input_file",
        nargs="?",
        help="Tệp JSON đầu vào; nếu bỏ qua thì đọc từ stdin.",
    )
    args = parser.parse_args()

    if args.input_file:
        with open(args.input_file, encoding="utf-8") as input_stream:
            orders = json.load(input_stream)
    else:
        orders = json.load(sys.stdin)

    if not isinstance(orders, list):
        raise ValueError("JSON đầu vào phải là một mảng.")

    seen_ids = set()
    results = [solve(order, seen_ids) for order in orders]
    json.dump(results, sys.stdout, ensure_ascii=False)
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()

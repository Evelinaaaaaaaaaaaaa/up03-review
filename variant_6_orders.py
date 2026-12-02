
ORDERS_FILE = "orders.txt"
REPORT_FILE = "report.txt"

DISCOUNT_HIGH_THRESHOLD = 5000
DISCOUNT_LOW_THRESHOLD = 1000
DISCOUNT_HIGH_RATE = 0.15  # 15% по условию варианта
DISCOUNT_LOW_RATE = 0.05   # 5% по условию варианта

STATUS_READY = 2
STATUS_PROCESSING = 1


def load_orders(path):
    with open(path, "r", encoding="utf-8") as file:
        raw = file.read()
    lines = raw.splitlines()
    return [line for line in lines if line.strip()]


def parse_order(line):
    parts = [part.strip() for part in line.split(",")]
    if len(parts) != 3:
        raise ValueError(f"Некорректная строка заказа: {line!r}")
    try:
        return {
            "id": int(parts[0]),
            "amount": float(parts[1]),
            "status": int(parts[2]),
        }
    except ValueError as exc:
        raise ValueError(f"Некорректная строка заказа: {line!r}") from exc


def apply_discount(total):
    if total > DISCOUNT_HIGH_THRESHOLD:
        total -= total * DISCOUNT_HIGH_RATE
    elif total > DISCOUNT_LOW_THRESHOLD:
        total -= total * DISCOUNT_LOW_RATE
    return total


def status_label(status):
    if status == STATUS_READY:
        return "готово"
    if status == STATUS_PROCESSING:
        return "в обработке"
    return "отменён"


def calc_final(orders):
    results = []
    for order in orders:
        net = apply_discount(order["amount"])
        results.append(
            {
                "id": order["id"],
                "status": status_label(order["status"]),
                "final": round(net, 2),
            }
        )
    return results


def save_report(results, path):
    with open(path, "w", encoding="utf-8") as file:
        for result in results:
            line = f"{result['id']};{result['status']};{result['final']}\n"
            file.write(line)


def print_summary(results):
    total = sum(result["final"] for result in results)
    print(f"Заказов: {len(results)}")
    print(f"Сумма: {total:.2f}")
    if not results:
        print("Средний чек: 0.00")
        return
    avg = total / len(results)
    print(f"Средний чек: {avg:.2f}")


def batch_final(orders):
    out = []
    for order in orders:
        net = apply_discount(order["amount"])
        out.append(round(net, 2))
    return out


def totals_by_status(results):
    acc = {}
    for result in results:
        status = result["status"]
        if status not in acc:
            acc[status] = 0.0
        acc[status] += result["final"]
    return acc


def main():
    lines = load_orders(ORDERS_FILE)
    orders = [parse_order(line) for line in lines]
    results = calc_final(orders)
    save_report(results, REPORT_FILE)
    print_summary(results)


if __name__ == "__main__":
    main()

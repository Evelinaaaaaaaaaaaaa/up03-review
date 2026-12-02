"""Обработка заказов интернет-магазина."""

ORDERS_FILE = "orders.txt"
REPORT_FILE = "report.txt"

# Источник: условие варианта / договорённость с заказчиком.
DISCOUNT_HIGH_THRESHOLD = 5000
DISCOUNT_LOW_THRESHOLD = 1000
DISCOUNT_HIGH_RATE = 0.15  # 15% по условию варианта
DISCOUNT_LOW_RATE = 0.05   # 5% по условию варианта

# Источник: формат файла orders.txt, согласован с автором.
STATUS_READY = 2
STATUS_PROCESSING = 1


def load_orders(path):
    """Читает непустые строки заказов из файла."""
    # ИСПРАВЛЕНО: используем with (закрывает файл автоматически)
    with open(path, "r", encoding="utf-8") as file:
        raw = file.read()
    lines = raw.splitlines()
    return [line for line in lines if line.strip()]


def parse_order(line):
    """Разбирает строку 'id,amount,status' в словарь заказа."""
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
    """Применяет скидку по сумме заказа."""
    # ИСПРАВЛЕНО: используем константы вместо магических чисел
    if total > DISCOUNT_HIGH_THRESHOLD:
        total -= total * DISCOUNT_HIGH_RATE
    elif total > DISCOUNT_LOW_THRESHOLD:
        total -= total * DISCOUNT_LOW_RATE
    return total


def status_label(status):
    """Возвращает текстовый статус заказа."""
    if status == STATUS_READY:
        return "готово"
    if status == STATUS_PROCESSING:
        return "в обработке"
    return "отменён"


def calc_final(orders):
    """Считает итоговую сумму и статус для каждого заказа."""
    results = []
    for order in orders:
        net = apply_discount(order["amount"])
        results.append(
            {
                "id": order["id"],
                "status": status_label(order["status"]), # ИСПРАВЛЕНО: убрано дублирование
                "final": round(net, 2),
            }
        )
    return results


def save_report(results, path):
    """Сохраняет отчёт в файл."""
    # ИСПРАВЛЕНО: используем with
    with open(path, "w", encoding="utf-8") as file:
        for result in results:
            line = f"{result['id']};{result['status']};{result['final']}\n"
            file.write(line)


def print_summary(results):
    """Печатает количество заказов, сумму и средний чек."""
    total = sum(result["final"] for result in results)
    print(f"Заказов: {len(results)}")
    print(f"Сумма: {total:.2f}")
    # ИСПРАВЛЕНО: проверка на пустой список (лечим блокер)
    if not results:
        print("Средний чек: 0.00")
        return
    avg = total / len(results)
    print(f"Средний чек: {avg:.2f}")


def batch_final(orders):
    """Возвращает итоговые суммы без статусов."""
    out = []
    for order in orders:
        net = apply_discount(order["amount"])
        out.append(round(net, 2))
    return out


def totals_by_status(results):
    """Суммирует итоговые суммы по текстовым статусам."""
    acc = {}
    for result in results:
        status = result["status"]
        if status not in acc:
            acc[status] = 0.0
        acc[status] += result["final"]
    return acc


def main():
    """Точка входа."""
    lines = load_orders(ORDERS_FILE)
    orders = [parse_order(line) for line in lines]
    results = calc_final(orders)
    save_report(results, REPORT_FILE)
    print_summary(results)


if __name__ == "__main__":
    main()

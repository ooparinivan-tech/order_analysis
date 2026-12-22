"""
Скрипт для генерации тестовых данных.
Создаёт два корректных CSV-файла и один испорченный.
"""
import random
from pathlib import Path

import pandas as pd

DATA_DIR = Path("data")
DATA_DIR.mkdir(parents=True, exist_ok=True)

STATUSES = ["Pending", "Shipped", "Delivered", "Cancelled", "Processing", "Returned", "On Hold"]
CURRENCIES = ["USD", "EUR", "GBP"]
PAYMENT_METHODS = ["credit_card", "paypal", "klarna"]
SHIPPING_METHODS = ["standard", "express", "fedex"]


def generate_orders(n: int, seed: int = 42) -> pd.DataFrame:
    """Генерирует n синтетических записей о заказах."""
    random.seed(seed)
    data = {
        "order_id": range(1, n + 1),
        "person_id": [random.randint(1, 5000) for _ in range(n)],
        "order_date": pd.date_range("2021-01-01", periods=n, freq="h").strftime("%Y-%m-%d").tolist()[:n],
        "status": [random.choice(STATUSES) for _ in range(n)],
        "total_amount": [round(random.uniform(10.0, 1000.0), 2) for _ in range(n)],
        "currency": [random.choice(CURRENCIES) for _ in range(n)],
        "payment_method": [random.choice(PAYMENT_METHODS) for _ in range(n)],
        "shipping_method": [random.choice(SHIPPING_METHODS) for _ in range(n)],
        "notes": ["" if random.random() > 0.05 else "special note" for _ in range(n)],
    }
    return pd.DataFrame(data)


# 1. Корректный файл на 10 000 записей
df_10k = generate_orders(10_000, seed=42)
df_10k.to_csv(DATA_DIR / "order_10000.csv", index=False)
print(f"Создан файл: order_10000.csv ({len(df_10k)} записей)")

# 2. Корректный файл на 100 000 записей
df_100k = generate_orders(100_000, seed=123)
df_100k.to_csv(DATA_DIR / "order_100000.csv", index=False)
print(f"Создан файл: order_100000.csv ({len(df_100k)} записей)")

# 3. Испорченный файл — БЕЗ обязательных колонок status и total_amount
broken_content = """order_id,person_id,order_date,currency,payment_method
1,100,2021-03-15,USD,credit_card
2,101,2021-03-16,EUR,paypal
3,102,2021-03-17,GBP,klarna
"""

(DATA_DIR / "broken_file.csv").write_text(broken_content, encoding="utf-8")
print("Создан испорченный файл: broken_file.csv (без колонок status и total_amount)")

print("\nГотово! Теперь можно запустить python run.py")
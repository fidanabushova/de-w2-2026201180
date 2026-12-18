"""Addım 2: pandas ilə təmizləmə + cleaning_log.csv.

Təmizləmə addımları src/steps/ qovluğundakı fayllardır (c*_ müştərilər, o*_ sifarişlər).
Skript orada OLAN addımları ad sırası ilə tətbiq edir. Yeni addım əlavə edəndə
skripti yenidən işlədin: cleaning_log.csv yenilənir.
"""
import importlib
import pkgutil
import sys

import pandas as pd

import steps
from common import CUSTOMERS, DATA, ORDERS, CleaningLog


def load_steps(prefix):
    names = sorted(m.name for m in pkgutil.iter_modules(steps.__path__) if m.name.startswith(prefix))
    return [importlib.import_module(f"steps.{n}") for n in names]


def read_orders():
    # keep_default_na=False: 'N/A' mətn kimi qalsın, onu özümüz sayaq
    return pd.read_csv(ORDERS, dtype={"amount": "string", "order_date": "string", "status": "string"},
                       keep_default_na=False)


def clean_customers(log):
    df = pd.read_json(CUSTOMERS, lines=True)
    for mod in load_steps("c"):
        df = mod.step(df, log)
    return df


def clean_orders(log):
    df = read_orders()
    for mod in load_steps("o"):
        df = mod.step(df, log)
    return df


def main():
    log = CleaningLog()
    customers = clean_customers(log)
    orders = clean_orders(log)
    if not log.rows:
        sys.exit("src/steps/ qovluğunda hələ addım yoxdur (README_FIDAN.md, addım 2).")
    customers.to_parquet(DATA / "customers_clean.parquet", index=False)
    orders.to_parquet(DATA / "orders_clean.parquet", index=False)
    log.save()
    print(f"\nmüştərilər: {len(customers)} sətir, sifarişlər: {len(orders)} sətir")


if __name__ == "__main__":
    main()

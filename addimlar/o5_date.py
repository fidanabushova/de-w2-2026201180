"""Vaxtında olma: mətn tarixi datetime-a çevir, dövrdən kənar (2027) tarixləri at."""
import pandas as pd

from rules import PERIOD_END


def step(df, log):
    n = len(df)
    dt = pd.to_datetime(df["order_date"], format="%d.%m.%Y", errors="coerce")
    assert dt.notna().all(), "parse olunmayan tarix var"
    future = dt > PERIOD_END
    values = df.loc[future, "order_date"].value_counts().to_dict()
    df = df.assign(order_date=dt).loc[~future]
    log.add("o5_gələcək_tarix_silindi", "orders", n, len(df), int(future.sum()), "vaxtında olma",
            f"tarix 2026-dan sonradır {values}; dd.mm.yyyy formatı datetime-a çevrildi")
    return df

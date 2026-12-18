"""Tamlıq/düzgünlük: amount = 'N/A' — məbləğsiz sifariş gəlirə yazıla bilməz."""
import pandas as pd


def step(df, log):
    n = len(df)
    num = pd.to_numeric(df["amount"], errors="coerce")
    bad = num.isna()
    values = df.loc[bad, "amount"].unique().tolist()
    df = df.loc[~bad].assign(amount=num[~bad].astype("float64"))
    log.add("o2_amount_N/A_silindi", "orders", n, len(df), int(bad.sum()), "tamlıq",
            f"amount ədəd deyil ({values}); doldurmaq (median) gəliri uydurmaq olardı -> silindi")
    return df

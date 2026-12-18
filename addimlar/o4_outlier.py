"""Dəqiqlik: ~500 dəfə şişirdilmiş məbləğlər. Silinmir, karantinə çıxarılır."""
from common import RESULTS
from rules import outlier_gap


def step(df, log):
    n = len(df)
    limit, normal_max, outlier_min = outlier_gap()
    out = df["amount"] > limit
    share = df.loc[out, "amount"].sum() / df["amount"].sum()
    df.loc[out].to_csv(RESULTS / "outliers_quarantine.csv", index=False)
    df = df.loc[~out]
    log.add("o4_outlier_karantin", "orders", n, len(df), int(out.sum()), "dəqiqlik",
            f"amount > {limit:.0f}: normal max {normal_max:.2f}, outlier min {outlier_min:.2f}; "
            f"bu {int(out.sum())} sətir ümumi məbləğin {share:.1%}-i idi -> results/outliers_quarantine.csv")
    return df

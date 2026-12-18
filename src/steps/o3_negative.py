"""Düzgünlük: mənfi məbləğ. Status-da 'refund' yoxdur, ona görə qaytarma deyil, xətadır."""


def step(df, log):
    n = len(df)
    neg = df["amount"] < 0
    by_status = df.loc[neg, "status"].str.lower().value_counts().to_dict()
    df = df.loc[~neg]
    log.add("o3_mənfi_məbləğ_silindi", "orders", n, len(df), int(neg.sum()), "düzgünlük",
            f"amount < 0, status bölgüsü {by_status} — qaytarma statusu yoxdur -> silindi")
    return df

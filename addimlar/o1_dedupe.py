"""Unikallıq: eyni sifariş sətri iki dəfə yazılıb."""


def step(df, log):
    n = len(df)
    dup_full = int(df.duplicated().sum())
    dup_id = int(df["order_id"].duplicated().sum())
    assert dup_full == dup_id, "order_id təkrarı tam təkrar deyil"
    df = df.drop_duplicates()
    log.add("o1_sifariş_dublikat", "orders", n, len(df), n - len(df), "unikallıq",
            f"{dup_full} sətir bütün sütunları ilə təkrardır (eyni order_id) -> silindi")
    return df

"""Unikallıq: eyni customer_id iki dəfə yazılıb."""


def step(df, log):
    n = len(df)
    dup_id = int(df["customer_id"].duplicated().sum())
    dup_full = int(df.duplicated().sum())
    assert dup_id == dup_full, "customer_id təkrarı tam təkrar deyil — ayrıca qərar lazımdır"
    df = df.drop_duplicates(subset="customer_id", keep="first")
    log.add("c2_customer_dublikat", "customers", n, len(df), n - len(df), "unikallıq",
            f"{dup_id} customer_id iki dəfə yazılıb, bütün sahələr eynidir -> birincisi saxlanıldı")
    return df

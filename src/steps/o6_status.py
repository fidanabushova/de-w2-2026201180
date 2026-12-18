"""Ardıcıllıq: 'Completed' və 'completed' eyni statusdur."""


def step(df, log):
    n = len(df)
    new = df["status"].str.strip().str.lower()
    changed = int((new != df["status"]).sum())
    df = df.assign(status=new.astype("category"))
    log.add("o6_status_kiçik_hərf", "orders", n, len(df), changed, "ardıcıllıq",
            f"'Completed' -> 'completed'; nəticədə {sorted(df['status'].unique().tolist())}")
    return df

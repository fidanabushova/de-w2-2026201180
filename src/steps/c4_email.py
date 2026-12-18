"""Tamlıq: email boşdur — silmirik, yalnız qeyd edirik."""


def step(df, log):
    n = len(df)
    missing = int(df["email"].isna().sum())
    log.add("c4_email_boş_saxlanıldı", "customers", n, len(df), missing, "tamlıq",
            f"{missing} müştərinin emaili yoxdur; gəlir analizinə təsir etmir -> saxlanıldı")
    return df

"""Ardıcıllıq: 3 telefon formatı -> +994XXXXXXXXX."""


def step(df, log):
    n = len(df)
    digits = df["phone"].str.replace(r"\D", "", regex=True)
    norm = "+994" + digits.str.replace(r"^(994|0)", "", regex=True)
    assert norm.str.fullmatch(r"\+994\d{9}").all()
    changed = int((norm != df["phone"]).sum())
    df = df.assign(phone=norm)
    log.add("c3_telefon_format", "customers", n, len(df), changed, "ardıcıllıq",
            "'+994 50 ...', '050-...', '(055) ...' -> +994XXXXXXXXX")
    return df

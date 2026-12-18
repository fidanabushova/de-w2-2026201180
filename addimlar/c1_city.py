"""Ardıcıllıq: bir şəhərin bir neçə yazılışı -> 4 standart ad."""
from rules import CITY_MAP, city_key


def step(df, log):
    n = len(df)
    new = df["city"].map(city_key).map(CITY_MAP)
    assert new.notna().all(), f"xəritədə olmayan şəhər: {df.loc[new.isna(), 'city'].unique()}"
    changed = int((new != df["city"]).sum())
    variants = df["city"].nunique()
    df = df.assign(city=new)
    log.add("c1_city_standartlaşdırma", "customers", n, len(df), changed, "ardıcıllıq",
            f"{variants} yazılış (BAKU, ' Bakı ', Gence, Sumgait...) NFC+strip+casefold ilə 4 şəhərə endirildi")
    return df

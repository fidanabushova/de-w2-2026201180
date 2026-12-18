"""Təmizləmə qaydaları: pandas və Polars versiyaları eyni qaydalardan istifadə edir."""
import unicodedata
from functools import lru_cache

import pandas as pd

from common import ORDERS

CITY_MAP = {  # NFC + strip + casefold edilmiş yazılış -> standart ad
    "bakı": "Bakı", "baku": "Bakı", "baki": "Bakı",
    "gəncə": "Gəncə", "gence": "Gəncə", "ganja": "Gəncə",
    "sumqayıt": "Sumqayıt", "sumgait": "Sumqayıt",
    "lənkəran": "Lənkəran", "lankaran": "Lənkəran",
}

PERIOD_END = pd.Timestamp("2026-12-31")  # data 2026-cı ili əhatə edir (DECISIONS.md, Q5)


def city_key(s: str) -> str:
    return unicodedata.normalize("NFC", s).strip().casefold()


@lru_cache(maxsize=1)
def outlier_gap():
    """Outlier həddi datanın özündən: müsbət məbləğləri sıralayıb ən böyük 1%-də
    iki qonşu dəyər arasındakı ən böyük nisbi sıçrayışı tapırıq (DECISIONS.md, Q4).

    Qaytarır: (hədd, normal_max, outlier_min).
    """
    raw = pd.read_csv(ORDERS, dtype=str, keep_default_na=False).drop_duplicates()
    amt = pd.to_numeric(raw["amount"], errors="coerce")
    s = amt[amt > 0].sort_values().to_numpy()
    top = s[int(len(s) * 0.99):]
    ratios = top[1:] / top[:-1]
    i = int(ratios.argmax())
    normal_max, outlier_min = float(top[i]), float(top[i + 1])
    limit = round((normal_max * outlier_min) ** 0.5, -1)  # həndəsi orta, 10-a yuvarlaqlaşdırılmış
    return limit, normal_max, outlier_min


def outlier_limit() -> float:
    return outlier_gap()[0]

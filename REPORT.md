# Həftə 2 — Hesabat · Fidan Abuşova · ID M2026201180 · M656a

**Data:** `python gen_w2.py 2026201180` (səbəb: DECISIONS.md, Q1) → `orders_2026201180.csv`, `customers_2026201180.jsonl`.

| Cədvəl | Başlanğıc | Son | Atılan |
|---|---:|---:|---:|
| orders | 61 518 | 60 548 | 970 |
| customers | 2 208 | 2 180 | 28 |

## 1. İlk baxışda 3 şübhəli məqam
1. `amount` sütununda 155 `N/A` və 266 mənfi dəyər var. Max 126 365.00-dir, median isə 33.05.
2. `city` sütununda 4 şəhər 11 fərqli yazılışla gəlir. `status`-da `completed` və `Completed` ayrı dəyərlər kimi sayılır.
3. 338 tam təkrar sifariş sətri, 28 təkrar `customer_id`. 117 sifarişin tarixi 15.03.2027-dir.

## 2. Altı keyfiyyət ölçüsü (cleaning_log.csv)

| Ölçü | Problem | Say | Nə etdim |
|---|---|---:|---|
| Tamlıq | `amount = 'N/A'` (o2) / boş `email` (c4) | 154 / 96 | sildim / saxladım |
| Unikallıq | təkrar sifariş (o1) / təkrar müştəri (c2) | 338 / 28 | birincisini saxladım |
| Düzgünlük | mənfi `amount` (o3) | 266 | sildim |
| Ardıcıllıq | şəhər (c1) / status (o6) / telefon (c3) | 1 327 / 15 065 / 2 180 | standartlaşdırdım |
| Vaxtında olma | 2027 tarixi (o5) | 117 | sildim |
| Dəqiqlik | ×500 məbləğ (o4) / müştərisi olmayan sifariş | 95 / 775 | karantin / "Naməlum" |

Bütün 6 ölçüdə problem tapıldı. Xamdakı rəqəmlər jurnaldakından böyük ola bilər, çünki təkrar sətirlər əvvəlcə silinir (məsələn, xamda 155 `N/A`, dublikatlar silindikdən sonra 154; xamda 97 boş email, 96).

## 3. Atılan sətir qrupları və səbəbləri
- **338 dublikat.** Bütün 5 sütun eynidir. Saxlasaydım, gəlir iki dəfə sayılardı.
- **154 N/A.** Məbləği olmayan sifariş gəlirə yazıla bilməz. Median ilə doldursaydım, uydurma gəlir yaranardı.
- **266 mənfi.** Datada "refund" statusu yoxdur, 135-i hətta `completed`-dir.
- **95 outlier.** Silinmədi, `results/outliers_quarantine.csv` faylına köçürüldü.
- **117 gələcək tarix.** Hamısı eyni gündür (15.03.2027), yəni sistem xətası.

## 4. Outlier-lər: niyə saxlamadım
Normal məbləğlərin maksimumu **870.99**-dir, növbəti dəyər isə **2 705.00**. Hədd bu boşluğun ortasında (həndəsi orta, 10-a yuvarlaqlaşdırılmış) avtomatik seçildi: **1 530**. Bu 95 sətir bütün məbləğin **46.3%**-ni təşkil edirdi. 500-ə bölmədim, çünki əmsalı mən təxmin edərdim, mənbədən gəlmir. Ona görə karantinə çıxardım.

## 5. Birləşdirmə
`merge(validate="many_to_one", indicator=True)`. Xam müştəri cədvəli ilə `validate` **MergeError** verdi, ona görə əvvəlcə dublikatlar silindi.
Nəticə: both = **59 773**, left_only = **775** (1.28%), right_only = 0. Tapılmayan `customer_id`-lər 2181–2210 aralığındadır. Bu sifarişləri **silmədim**, `city = "Naməlum"` yazdım. Onların tamamlanmış gəliri 18 356.69-dir, bu real satışdır.

## 6. Analitik nəticələr
- **(a)** Pivot `results/pivot_city_month_pandas.csv` faylındadır. Tamamlanmış gəlir cəmi **1 372 926.29**.
- **(b)** 1-ci və 2-ci sifariş arasındakı günlərin medianası **8 gündür** (2 180 müştəri, orta 12.3 gün).
- **(c)** Ən gəlirli şəhər Lənkərandır (358 962.50), ən gəlirli ay dekabrdır (120 341.25), ən gəlirli şəhər×ay xanası Lənkəran, dekabr (33 495.62).

## 7. pandas və Polars

| | 1 | 2 | 3 | Orta |
|---|---:|---:|---:|---:|
| pandas | 0.198 | 0.188 | 0.192 | **0.193 s** |
| Polars lazy | 0.032 | 0.031 | 0.028 | **0.030 s** |

Nəticələr eynidir (`assert_frame_equal`). Mənim datamda Polars **6.4 dəfə** sürətlidir. `explain()` çıxışında optimallaşdırıcının dəyişiklikləri görünür: `amount` filtrləri birləşib, müştəri faylından yalnız lazım olan sütunlar oxunur (`PROJECT 2/4 COLUMNS`).

**Məsləhətlərdən öyrəndiklərim:**
- `sample(15, random_state=1)` 3 `Completed` göstərdi, `head(5)` isə heç nə göstərmədi.
- `' Bakı '.encode()` ekranda eyni görünən dəyərin baytlarının fərqli olduğunu göstərdi.
- Dublikat müştəri gəliri 17 587.38 şişirdir (1 372 926.29 → 1 390 513.67, +782 sətir).

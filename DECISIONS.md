# Qərar jurnalı · M2026201180

## Q1. Generatora hansı ID verilir
- **Seçim:** `python gen_w2.py 2026201180`, yəni ID-nin rəqəm hissəsi.
- **Rədd edilən:** `M2026201180`.
- **Niyə:** `int(sys.argv[1])` "M" hərfi ilə `ValueError` verir.

## Q2. Boş məbləğ (`N/A`, 154 sətir): silmək yoxsa doldurmaq
- **Seçim:** silmək.
- **Rədd edilən:** median və ya orta ilə doldurmaq.
- **Niyə:** doldurmaq 154 × median (33.05) ≈ 5 089.70 uydurma gəlir yaradardı. Sifarişin məbləği bilinmirsə, onun gəliri də bilinmir.

## Q3. Mənfi məbləğ (266 sətir)
- **Seçim:** silmək.
- **Rədd edilən:** `abs()` ilə müsbətə çevirmək və ya "qaytarma" kimi saxlamaq.
- **Niyə:** datada `refund` statusu yoxdur, mənfi sətirlərdən 135-i `completed`-dir. `abs()` mənim fərziyyəm olardı.

## Q4. Outlier-lər (95 sətir)
- **Seçim:** hədd datadan avtomatik tapılır, yəni ən böyük məbləğlər arasındakı ən böyük boşluq (normal max 870.99 → outlier min 2 705.00, hədd 1 530). Outlier-lər karantinə çıxarılır.
- **Rədd edilən:** (a) saxlamaq; (b) 500-ə bölmək; (c) IQR qaydası (Q3 + 1.5·IQR).
- **Niyə:** saxlasaydım, bu sətirlər bütün məbləğin 46.3%-ni təşkil edərdi. Bölmək əmsalı mənim təxminimdir. IQR qaydası isə çox normal sifarişi səhvən outlier sayardı.

## Q5. Gələcək tarix: hansı kəsim
- **Seçim:** 2026-12-31-dən sonrakılar atılır (117 sətir).
- **Rədd edilən:** bugünkü tarix.
- **Niyə:** generator bütün 2026-cı il üçün sifariş yaradır. Bugünlə kəssəydim, real dekabr sifarişlərini atardım.

## Q6. Müştərisi tapılmayan 775 sifariş
- **Seçim:** saxlamaq, `city = "Naməlum"`.
- **Rədd edilən:** `inner join` ilə atmaq.
- **Niyə:** məbləğ, tarix və status düzgündür, tamamlanmış gəlir 18 356.69-dir.

## Q7. Müştəri dublikatları
- **Seçim:** `drop_duplicates(subset="customer_id")`, amma əvvəl təkrarların **tam** təkrar olduğunu `assert` ilə yoxlayıram.
- **Rədd edilən:** dublikatları saxlayıb `validate`-siz birləşdirmək.
- **Niyə:** dublikatla birləşmə gəliri 17 587.38 artırır (1 372 926.29 → 1 390 513.67).

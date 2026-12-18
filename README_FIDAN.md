# Həftə 2 — Fidan Abuşova üçün addım-addım təlimat

Bu paketdə tapşırığın kodu hazırdır. Datanı, nəticələri, ekran görüntülərini və commit-ləri **siz öz kompüterinizdə** yaradırsınız. Bunun səbəbi tapşırığın qaydasıdır: ekranda sizin `whoami` və `date` nəticəniz görünməlidir, rəqəmlər isə sizin ID-nizlə yaradılan datadan çıxmalıdır.

Bu həftə **hər təmizləmə addımı ayrıca commit olmalıdır**. Ona görə 10 təmizləmə addımı `addimlar` qovluğunda ayrı fayllardır: onları bir-bir `src\steps` qovluğuna köçürür, işlədir və commit edirsiniz.

Bütün iş təxminən 1 saat çəkir.

---

## 0. Hazırlıq

1. Python 3.12 və Git artıq quraşdırılıbsa (Həftə 1), bu addımı keçin. Yoxdursa, Həftə 1 təlimatındakı kimi quraşdırın.
2. Bu qovluğu Masaüstünə köçürün və adını dəyişin: **`de-w2-M2026201180`**.
3. **ID-ni yoxlayın:** `src\common.py`-də `STUDENT_ID = "M2026201180"` yazılıb. Fərqlidirsə, burada düzəldin.
4. Qovluğu açın, ünvan sətrinə `powershell` yazıb Enter basın.

```powershell
git init -b main
git config user.name "Fidan Abuşova"
git config user.email "sizin-github-emailiniz@example.com"
```

> **Ekran görüntüsü:** `Win + Shift + S`, sonra Paint-ə yapışdırıb (`Ctrl + V`) `screenshots` qovluğunda göstərilən adla saxlayın. Hər ekrandan əvvəl `.\ekran.ps1` işlədin: o, ID-ni, `whoami` və `date` nəticəsini çap edir. Pəncərənin içinə klikləməyin, yoxsa çıxış dayanar.

---

## Addım 1 — Mühit və data

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
mkdir data; cd data; python ..\gen_w2.py 2026201180; cd ..
```
(`Activate.ps1` xəta versə: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, sonra yenidən.)

```powershell
git add .gitignore requirements.txt gen_w2.py ekran.ps1
git commit -m "Mühit: venv (pandas, polars), requirements.txt, .gitignore, generator"
```

## Addım 2 — Tanıma

**Ekran `screenshots\01a_tanima_orders.png`:**
```powershell
cls; .\ekran.ps1; python src\explore.py orders
```
**Ekran `screenshots\01b_tanima_customers.png`:**
```powershell
cls; .\ekran.ps1; python src\explore.py customers
```
Sonuncu ekranın altında 3 şübhəli məqam çap olunur, onları hesabata yazacaqsınız.

```powershell
git add src\common.py src\explore.py
git commit -m "Tanıma: shape, info, isna, value_counts və 3 şübhəli məqam"
git add src\rules.py src\clean_pandas.py src\steps\__init__.py
git commit -m "Təmizləmə çərçivəsi: qaydalar və cleaning_log"
```

## Addım 3 — Təmizləmə: 10 addım, hər biri ayrıca commit

Hər sətirdə eyni 3 iş var: faylı köçürmək, skripti işlətmək (jurnala yeni sətir əlavə olunur) və commit etmək. Əmrləri bir-bir işlədin:

```powershell
copy addimlar\c1_city.py src\steps\;      python src\clean_pandas.py; git add src\steps\c1_city.py cleaning_log.csv;      git commit -m "Təmizləmə c1: şəhər yazılışlarının standartlaşdırılması"
copy addimlar\c2_dedupe.py src\steps\;    python src\clean_pandas.py; git add src\steps\c2_dedupe.py cleaning_log.csv;    git commit -m "Təmizləmə c2: dublikat müştərilər"
copy addimlar\c3_phone.py src\steps\;     python src\clean_pandas.py; git add src\steps\c3_phone.py cleaning_log.csv;     git commit -m "Təmizləmə c3: telefon formatı"
copy addimlar\c4_email.py src\steps\;     python src\clean_pandas.py; git add src\steps\c4_email.py cleaning_log.csv;     git commit -m "Təmizləmə c4: boş email qeydi"
copy addimlar\o1_dedupe.py src\steps\;    python src\clean_pandas.py; git add src\steps\o1_dedupe.py cleaning_log.csv;    git commit -m "Təmizləmə o1: tam təkrar sifarişlər"
copy addimlar\o2_amount_na.py src\steps\; python src\clean_pandas.py; git add src\steps\o2_amount_na.py cleaning_log.csv; git commit -m "Təmizləmə o2: N/A məbləğli sətirlər"
copy addimlar\o3_negative.py src\steps\;  python src\clean_pandas.py; git add src\steps\o3_negative.py cleaning_log.csv;  git commit -m "Təmizləmə o3: mənfi məbləğlər"
copy addimlar\o4_outlier.py src\steps\;   python src\clean_pandas.py; git add src\steps\o4_outlier.py cleaning_log.csv;   git commit -m "Təmizləmə o4: outlier-lər karantinə"
copy addimlar\o5_date.py src\steps\;      python src\clean_pandas.py; git add src\steps\o5_date.py cleaning_log.csv;      git commit -m "Təmizləmə o5: tarix və 2027 tarixləri"
copy addimlar\o6_status.py src\steps\;    python src\clean_pandas.py; git add src\steps\o6_status.py cleaning_log.csv;    git commit -m "Təmizləmə o6: status yazılışı"
```

**Ekran `screenshots\02_temizleme.png`:**
```powershell
cls; .\ekran.ps1; python src\clean_pandas.py; Import-Csv cleaning_log.csv -Encoding UTF8 | Format-Table addım, cədvəl, əvvəl_sətir, sonra_sətir, təsir_edən_sətir, ölçü -AutoSize
```

> **o4 (outlier) haqqında:** hədd sizin datanızdan avtomatik tapılır, yəni normal məbləğlərlə 500 dəfə şişirdilmiş məbləğlər arasındakı ən böyük boşluq. `cleaning_log.csv`-də o4 sətrinin "səbəb" sütununda normal maksimum, outlier minimumu və seçilən hədd yazılır. Müdafiədə bunu izah edə bilməlisiniz.

## Addım 4 — Birləşdirmə və analitika

**Ekran `screenshots\03_birlesdirme_analitika.png`** (pəncərəni geniş açın, cədvəl enlidir):
```powershell
cls; .\ekran.ps1; python src\merge_analytics.py
```
```powershell
git add src\merge_analytics.py results\pivot_city_month_pandas.csv
git commit -m "Birləşdirmə (validate, indicator), şəhər×ay pivot, 1-2-ci sifariş medianası"
```

## Addım 5 — pandas və Polars

**Ekran `screenshots\04a_polars_muqayise.png`:**
```powershell
cls; .\ekran.ps1; python src\polars_lazy.py
```
**Ekran `screenshots\04b_polars_explain.png`:**
```powershell
cls; .\ekran.ps1; python src\polars_lazy.py explain
```
```powershell
git add src\polars_lazy.py results\timing.csv results\polars_explain.txt results\pivot_city_month_polars.csv
git commit -m "Polars lazy: təmizləmə + pivot, pandas ilə müqayisə, 3 ölçmə, explain()"
```

## Addım 6 — Məsləhətlər və hesabat

**Ekran `screenshots\05_meslehetler.png`:**
```powershell
cls; .\ekran.ps1; python src\tips.py
```

`REPORT.md` və `DECISIONS.md`-də `____` yerləri **öz ekranlarınızdakı rəqəmlərlə** doldurun. Hər boşluğun yanında rəqəmin haradan götürüləcəyi yazılıb.

```powershell
git add src\tips.py
git commit -m "Məsləhətlər: sample(15), describe, unicode baytları, dublikat müştərinin təsiri"
git add REPORT.md DECISIONS.md AI_USAGE.md README_FIDAN.md src\make_word.py addimlar
git commit -m "Hesabat: REPORT, DECISIONS, AI_USAGE"
git add screenshots
git commit -m "Ekran görüntüləri: tanıma, təmizləmə, birləşdirmə, Polars, məsləhətlər"
```

**Ekran `screenshots\06_git.png`:**
```powershell
cls; .\ekran.ps1; git log --oneline; git status --short --ignored
```
```powershell
git add screenshots\06_git.png
git commit -m "Ekran görüntüsü: git log"
```

## Addım 7 — GitHub və təhvil

1. https://github.com/new səhifəsində **`de-w2-M2026201180`** adlı **Public** repozitoriya yaradın.
2. `<istifadəçi-adınız>` yerinə öz GitHub adınızı yazın:
```powershell
git remote add origin https://github.com/<istifadəçi-adınız>/de-w2-M2026201180.git
git push -u origin main
```
3. Classroom-da linki əlavə edib **Turn in** basın.

## Addım 8 — Word faylı (istəyə bağlı)

```powershell
python src\make_word.py
```
**`Hefte2_M2026201180.docx`** yaranır. İçində adınız, ID, qrup, GitHub linki, ümumi nəticə, təmizləmə jurnalı, 6 keyfiyyət ölçüsü, pivot, pandas/Polars cədvəli, 8 ekranınız və hesabat olur. Bütün rəqəmlər sizin nəticələrinizdən avtomatik götürülür.

---

## Müdafiəyə hazırlıq (vacib)

Müəllim təmizləmə qaydalarınızdan birini dəyişməyi istəyəcək və yeni sətir sayını göstərməyinizi tələb edəcək. Məşq edin:
- **N/A-nı silmək əvəzinə median ilə doldurmaq:** `src\steps\o2_amount_na.py`-də dəyişin, `python src\clean_pandas.py` işlədin və `cleaning_log.csv`-də sonrakı addımların sətir sayının necə dəyişdiyini göstərin.
- **Outlier həddini əl ilə vermək:** `src\steps\o4_outlier.py`-də `limit` dəyişənini, məsələn `limit = 500` edin.
- **Tarix kəsimini dəyişmək:** `src\rules.py`-də `PERIOD_END`-i bugünkü tarix edin.

Hər addımın niyə o ardıcıllıqla getdiyini bilin: dublikatlar birinci silinir, sonra tiplər çevrilir, sonra dəyər qaydaları tətbiq olunur. Bir də `validate="many_to_one"` və `indicator=True`-nun nə etdiyini bilin.

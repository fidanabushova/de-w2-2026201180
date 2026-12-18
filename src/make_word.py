"""Word hesabatı: ÖZ ekran görüntüləriniz və ÖZ nəticələrinizlə (Həftə 2).

Bütün rəqəmlər sizin datanızdan, cleaning_log.csv-dən və results/ qovluğundan avtomatik götürülür.
İstifadə (bütün addımlar bitəndən və GitHub-a push edəndən sonra):
    python src/make_word.py
Nəticə: Hefte2_<ID>.docx (layihə qovluğunda).
"""
import csv
import datetime
import re
import subprocess
import sys

import pandas as pd
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

import merge_analytics as ma
import rules
from common import CUSTOMERS, LOG_PATH, ORDERS, RESULTS, ROOT, SEED_ID, STUDENT_ID

FULL_NAME = "Fidan Abuşova"
GROUP = "M656a"
FONT = "Calibri"
NAVY, BLUE, GRAY = RGBColor(0x1F, 0x38, 0x64), RGBColor(0x2E, 0x55, 0x97), RGBColor(0x55, 0x55, 0x55)
SHOTS = ["01a_tanima_orders.png", "01b_tanima_customers.png", "02_temizleme.png", "03_birlesdirme_analitika.png",
         "04a_polars_muqayise.png", "04b_polars_explain.png", "05_meslehetler.png", "06_git.png"]


def az(x, d=2):
    """1234567.891 -> '1 234 567.89'."""
    return f"{x:,.{d}f}".replace(",", " ")


def git(*args):
    try:
        return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
    except Exception:
        return ""


def collect():
    if not LOG_PATH.exists() or not (RESULTS / "timing.csv").exists():
        sys.exit("cleaning_log.csv və ya results/timing.csv tapılmadı: əvvəlcə addım 2–5-in skriptlərini işlədin.")
    r = {}
    raw_o = pd.read_csv(ORDERS, dtype=str, keep_default_na=False)
    raw_c = pd.read_json(CUSTOMERS, lines=True)
    amt = pd.to_numeric(raw_o["amount"], errors="coerce")
    r.update(o_start=len(raw_o), c_start=len(raw_c), raw_na=int(amt.isna().sum()), raw_neg=int((amt < 0).sum()),
             raw_max=float(amt.max()), raw_median=float(amt.median()), raw_dup_o=int(raw_o.duplicated().sum()),
             raw_dup_c=int(raw_c["customer_id"].duplicated().sum()),
             raw_2027=int(raw_o["order_date"].str.endswith("2027").sum()), city_variants=raw_c["city"].nunique())

    with open(LOG_PATH, encoding="utf-8-sig") as f:
        r["log"] = list(csv.DictReader(f))
    r["L"] = {row["addım"].split("_")[0]: row for row in r["log"]}
    r["o_end"] = int(r["L"]["o6"]["sonra_sətir"])
    r["c_end"] = int(r["L"]["c4"]["sonra_sətir"])
    r["out_share"] = float(re.search(r"([\d.]+)%-i idi", r["L"]["o4"]["səbəb"]).group(1))
    r["neg_status"] = re.search(r"\{.*\}", r["L"]["o3"]["səbəb"]).group(0)
    r["limit"], r["normal_max"], r["outlier_min"] = rules.outlier_gap()
    q = pd.read_csv(RESULTS / "outliers_quarantine.csv")
    r["out_completed"] = int((q["status"].str.lower() == "completed").sum())
    r["out_completed_sum"] = float(q.loc[q["status"].str.lower() == "completed", "amount"].sum())
    r["q3"] = float(amt.quantile(0.75))
    r["iqr_limit"] = r["q3"] + 1.5 * (r["q3"] - float(amt.quantile(0.25)))

    r["A"] = ma.analyze()
    m = r["A"]["m"]
    c_raw_fixed = raw_c.assign(city=raw_c["city"].map(rules.city_key).map(rules.CITY_MAP))
    orders = m.drop(columns=["_merge", "city"])
    bad = orders.merge(c_raw_fixed[["customer_id", "city"]], on="customer_id", how="left")
    rev = lambda d: d.loc[d["status"] == "completed", "amount"].sum()
    r["dup_extra_rows"] = len(bad) - len(orders)
    r["dup_extra_rev"] = float(rev(bad) - rev(m))
    s = raw_o.sample(15, random_state=1)
    r["sample_completed"] = int(s["status"].eq("Completed").sum())

    with open(RESULTS / "timing.csv", encoding="utf-8") as f:
        t = list(csv.DictReader(f))
    r["t_pd"] = [float(x["pandas_s"]) for x in t]
    r["t_pl"] = [float(x["polars_s"]) for x in t]
    r["commits"] = len(git("rev-list", "--all").splitlines())
    url = git("remote", "get-url", "origin")
    r["github"] = url.removesuffix(".git") if url else "______________________"
    return r


# ------------------------------------------------------------------ Word köməkçiləri
def shade(cell, fill):
    tcpr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tcpr.append(shd)


def borders(table, color="BFBFBF"):
    tblpr = table._tbl.tblPr
    b = OxmlElement("w:tblBorders")
    for side in ["top", "left", "bottom", "right", "insideH", "insideV"]:
        e = OxmlElement(f"w:{side}")
        e.set(qn("w:val"), "single")
        e.set(qn("w:sz"), "4")
        e.set(qn("w:color"), color)
        b.append(e)
    tblpr.append(b)


class Doc:
    def __init__(self):
        self.d = Document()
        self.fig = 0
        st = self.d.styles
        st["Normal"].font.name = FONT
        st["Normal"].font.size = Pt(11)
        st["Normal"].paragraph_format.space_after = Pt(6)
        for name, size, color, before in [("Title", 20, NAVY, 0), ("Heading 1", 15, NAVY, 18), ("Heading 2", 12, BLUE, 10)]:
            s = st[name]
            s.font.name, s.font.size, s.font.bold, s.font.color.rgb = FONT, Pt(size), True, color
            s.paragraph_format.space_before, s.paragraph_format.space_after = Pt(before), Pt(6)
            s.paragraph_format.keep_with_next = True
            rpr = s.element.get_or_add_rPr()
            fonts = rpr.find(qn("w:rFonts"))
            if fonts is None:
                fonts = OxmlElement("w:rFonts")
                rpr.append(fonts)
            for a in ["w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"]:
                fonts.set(qn(a), FONT)
            for a in ["w:asciiTheme", "w:hAnsiTheme", "w:cstheme", "w:eastAsiaTheme"]:
                fonts.attrib.pop(qn(a), None)
        ppr = st["Title"].element.pPr
        if ppr is not None and ppr.find(qn("w:pBdr")) is not None:
            ppr.remove(ppr.find(qn("w:pBdr")))  # başlıq altındakı xətti sil
        sec = self.d.sections[0]
        sec.page_width, sec.page_height = Cm(21), Cm(29.7)
        sec.left_margin = sec.right_margin = sec.top_margin = sec.bottom_margin = Cm(2)
        self._footer(sec)

    def _footer(self, sec):
        p = sec.footer.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(f"{FULL_NAME} · {STUDENT_ID} · Həftə 2 · səh. ")
        run.font.size, run.font.color.rgb = Pt(8), RGBColor(0x88, 0x88, 0x88)
        r2 = p.add_run()
        r2.font.size, r2.font.color.rgb = Pt(8), RGBColor(0x88, 0x88, 0x88)
        for tag, text in [("begin", None), (None, "PAGE"), ("end", None)]:
            if tag:
                e = OxmlElement("w:fldChar")
                e.set(qn("w:fldCharType"), tag)
            else:
                e = OxmlElement("w:instrText")
                e.set(qn("xml:space"), "preserve")
                e.text = text
            r2._r.append(e)

    def p(self, *parts, size=None, color=None):
        par = self.d.add_paragraph()
        for part in parts:
            if isinstance(part, tuple):
                kind, text = part
                run = par.add_run(text)
                if kind == "b":
                    run.bold = True
                elif kind == "code":
                    run.font.name, run.font.size = "Consolas", Pt(10)
            else:
                run = par.add_run(part)
            if size:
                run.font.size = Pt(size)
            if color:
                run.font.color.rgb = color
        return par

    def bullet(self, *parts):
        par = self.p(*parts)
        par.style = self.d.styles["List Bullet"]
        par.paragraph_format.space_after = Pt(3)

    def h1(self, t):
        self.d.add_heading(t, level=1)

    def h2(self, t):
        self.d.add_heading(t, level=2)

    def table(self, header, rows, widths_cm, left_cols=1):
        t = self.d.add_table(rows=1 + len(rows), cols=len(header))
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        borders(t)
        for r, row in enumerate([header] + rows):
            for c, val in enumerate(row):
                cell = t.cell(r, c)
                cell.width = Cm(widths_cm[c])
                par = cell.paragraphs[0]
                par.paragraph_format.space_after = Pt(0)
                par.alignment = WD_ALIGN_PARAGRAPH.LEFT if c < left_cols else WD_ALIGN_PARAGRAPH.RIGHT
                run = par.add_run(str(val))
                run.font.size = Pt(9.5)
                if r == 0:
                    run.bold = True
                    shade(cell, "DCE6F1")
        self.d.add_paragraph()

    def shot(self, fname, caption):
        path = ROOT / "screenshots" / fname
        self.fig += 1
        if not path.exists():
            self.p(f"[screenshots/{fname} tapılmadı]", color=RGBColor(0xC0, 0, 0))
            return False
        self.d.add_picture(str(path), width=Cm(15.5))
        pic = self.d.paragraphs[-1]
        pic.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pic.paragraph_format.keep_with_next = True
        cap = self.p(f"Şəkil {self.fig}. {caption}", size=9, color=GRAY)
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cap.runs[0].italic = True
        cap.paragraph_format.space_after = Pt(12)
        return True


# ------------------------------------------------------------------ sənəd
MONTHS = {1: "yanvar", 2: "fevral", 3: "mart", 4: "aprel", 5: "may", 6: "iyun", 7: "iyul", 8: "avqust",
          9: "sentyabr", 10: "oktyabr", 11: "noyabr", 12: "dekabr"}


def main():
    r = collect()
    A, L = r["A"], r["L"]
    mean = lambda xs: sum(xs) / len(xs)
    t_pd, t_pl = mean(r["t_pd"]), mean(r["t_pl"])
    aff = lambda k: int(L[k]["təsir_edən_sətir"])

    D = Doc()
    D.d.add_heading("Həftə 2 — Çirkli datanın təmizlənməsi", level=0)
    D.p("Python ilə Data Mühəndisliyi · AzTU", size=12, color=RGBColor(0x44, 0x44, 0x44))
    D.d.add_paragraph()
    for label, value in [("Ad, soyad: ", FULL_NAME), ("Tələbə ID: ", STUDENT_ID), ("Qrup: ", GROUP),
                         ("GitHub: ", r["github"]), ("Tarix: ", datetime.date.today().strftime("%d.%m.%Y"))]:
        D.p(("b", label), value)
    D.d.add_paragraph()
    D.p(("b", "Qeyd: "), "data ", ("code", f"python gen_w2.py {SEED_ID}"),
        " ilə yaradılıb (gen_w2.py ID-ni int() ilə oxuyur; DECISIONS.md, Q1). Ekran görüntüləri mənim "
        "kompüterimdə PowerShell pəncərəsində çəkilib; hər birində ID, whoami və date görünür.")

    D.h1("Ümumi nəticə")
    D.table(["Cədvəl", "Başlanğıc", "Son", "Atılan"], [
        ["orders", az(r["o_start"], 0), az(r["o_end"], 0),
         f"{az(r['o_start'] - r['o_end'], 0)} ({(r['o_start'] - r['o_end']) / r['o_start']:.2%})"],
        ["customers", az(r["c_start"], 0), az(r["c_end"], 0), az(r["c_start"] - r["c_end"], 0)],
    ], [5.3, 3.8, 3.8, 3.8])

    D.h1("1. Tanıma")
    D.p("İlk baxışda 3 şübhəli məqam:")
    D.bullet(f"amount: {r['raw_na']} 'N/A' (pandas onu səssizcə NaN edir), {r['raw_neg']} mənfi dəyər; "
             f"max {az(r['raw_max'])}, median isə {r['raw_median']:.2f}.")
    D.bullet(f"Şəhər {r['city_variants']} fərqli yazılışla gəlir (BAKU, ' Bakı ', Gence, Sumgait…); "
             "status-da 'completed' və 'Completed' ayrıdır.")
    D.bullet(f"{r['raw_dup_o']} tam təkrar sifariş, {r['raw_dup_c']} təkrar customer_id; "
             f"{r['raw_2027']} sifarişin tarixi 2027-dir.")
    D.shot("01a_tanima_orders.png", "orders: shape, info(), isna().sum(), status.value_counts()")
    D.shot("01b_tanima_customers.png", "customers: shape, info(), isna().sum(), city.value_counts() və şübhəli məqamlar")

    D.h1("2. Təmizləmə jurnalı")
    D.p("cleaning_log.csv (səbəb sütunu faylda tam yazılıb):")
    D.table(["Addım", "Cədvəl", "Əvvəl", "Sonra", "Təsir", "Ölçü"],
            [[x["addım"], x["cədvəl"], x["əvvəl_sətir"], x["sonra_sətir"], x["təsir_edən_sətir"], x["ölçü"]]
             for x in r["log"]], [5.1, 2.1, 1.85, 1.85, 1.75, 4.05], left_cols=2)
    D.h2("Altı keyfiyyət ölçüsü")
    D.table(["Ölçü", "Problem", "Say", "Qərar"], [
        ["Tamlıq", "amount = 'N/A' / boş email", f"{aff('o2')} / {aff('c4')}", "silindi / saxlanıldı"],
        ["Unikallıq", "təkrar sifariş / təkrar müştəri", f"{aff('o1')} / {aff('c2')}", "birincisi saxlanıldı"],
        ["Düzgünlük", "mənfi amount", str(aff("o3")), "silindi"],
        ["Ardıcıllıq", "şəhər / status / telefon formatı",
         f"{az(aff('c1'), 0)} / {az(aff('o6'), 0)} / {az(aff('c3'), 0)}", "standartlaşdırıldı"],
        ["Vaxtında olma", "15.03.2027 tarixi", str(aff("o5")), "silindi"],
        ["Dəqiqlik", "×500 məbləğ / müştərisiz sifariş", f"{aff('o4')} / {A['left_only']}", "karantin / 'Naməlum'"],
    ], [3.0, 5.8, 3.7, 4.2], left_cols=4)
    D.p("Bütün 6 ölçüdə problem tapıldı. Xamdakı rəqəmlər jurnaldakından böyük ola bilər, çünki dublikatlar əvvəl silinir.")
    D.shot("02_temizleme.png", "clean_pandas.py və cleaning_log.csv")

    D.h1("3. Birləşdirmə")
    D.p("Xam müştəri cədvəli ilə ", ("code", 'validate="many_to_one"'),
        f" MergeError verdi, ona görə əvvəl {aff('c2')} dublikat silindi. indicator nəticəsi: both = "
        f"{az(A['both'], 0)}, left_only = {A['left_only']} ({A['left_only'] / A['n']:.2%}), right_only = {A['right_only']}.")
    D.p(f"Müştərisi tapılmayan {A['left_only']} sifarişin customer_id-si {A['orphan_min']}–{A['orphan_max']} "
        f"aralığındadır, cədvəldə isə max {A['cust_max']}-dir. Bu sifarişlər silinmədi, şəhər 'Naməlum' yazıldı: "
        f"məbləğ, tarix və status düzgündür, tamamlanmış gəlirləri {az(A['orphan_rev'])}-dir.")

    D.h1("4. Analitik cədvəllər")
    D.p("(a) Şəhər × ay gəliri, yalnız completed (tam ədədə yuvarlaqlaşdırılıb):")
    pv = A["pivot"]
    D.table(["Şəhər"] + [str(c) for c in pv.columns],
            [[city] + [az(v, 0) for v in row] for city, row in zip(pv.index, pv.to_numpy())],
            [2.18] + [1.21] * 12)
    D.bullet(("b", "(b) "), f"1-ci və 2-ci sifariş arasındakı günlərin medianası {A['median_days']:.1f} gündür "
             f"({az(A['gap_n'], 0)} müştəri, orta {A['mean_days']:.1f}).")
    D.bullet(("b", "(c) "), f"Ən gəlirli şəhər {A['top_city']} ({az(A['top_city_rev'])}), ay "
             f"{MONTHS[A['top_month']]} ({az(A['top_month_rev'])}), şəhər×ay xanası {A['top_cell'][0]}, "
             f"{MONTHS[A['top_cell'][1]]} ({az(A['top_cell_rev'])}).")
    D.bullet(("b", "Cəmi: "), f"tamamlanmış gəlir {az(A['total'])}.")
    D.shot("03_birlesdirme_analitika.png", "Birləşdirmə (validate, indicator), pivot, mediana, ən gəlirli ay və şəhər")

    D.h1("5. pandas və Polars")
    D.table(["", "1", "2", "3", "Orta"], [
        ["pandas"] + [f"{x:.3f}" for x in r["t_pd"]] + [f"{t_pd:.3f} s"],
        ["Polars lazy"] + [f"{x:.3f}" for x in r["t_pl"]] + [f"{t_pl:.3f} s"],
    ], [4.5, 2.8, 2.8, 2.8, 3.8])
    D.p(f"Təmizləmə və 4(a) pivotu iki üsulla eyni nəticə verdi (assert_frame_equal). Mənim datamda Polars "
        f"{t_pd / t_pl:.1f} dəfə sürətlidir. explain() çıxışında optimallaşdırıcı amount filtrlərini birləşdirib, "
        "is_not_null()-u artıq kimi atıb, müştəri faylından yalnız lazım olan sütunları oxuyur.")
    D.shot("04a_polars_muqayise.png", "pandas və Polars: nəticə müqayisəsi və 3 ölçmə")
    D.shot("04b_polars_explain.png", "Polars lazy planı: explain(optimized=True)")

    D.h1("6. Hesabat (qısa)")
    D.h2("Outlier-ləri niyə saxlamadım")
    D.p(f"Normal məbləğlərin maksimumu {r['normal_max']:.2f}-dir, növbəti dəyər isə {az(r['outlier_min'])}; "
        f"həddi bu boşluğun ortasında, {r['limit']:.0f} qoydum. Bu {aff('o4')} sətir bütün məbləğin "
        f"{r['out_share']:.1f}%-ni təşkil edirdi. Onlardan {r['out_completed']} completed outlier gəliri "
        f"{az(r['out_completed_sum'])} artırardı (bütün təmiz gəlir {az(A['total'])}). 500-ə bölmədim, çünki əmsal "
        "mənim təxminimdir. Sətirlər karantinə çıxarıldı (results/outliers_quarantine.csv).")
    D.h2("Atılan qruplar")
    D.bullet(f"{aff('o1')} dublikat: gəlir ikiqat sayılardı.")
    D.bullet(f"{aff('o2')} N/A: median ilə doldurmaq ~{az(aff('o2') * r['raw_median'], 0)} uydurma gəlir yaradardı.")
    D.bullet(f"{aff('o3')} mənfi: refund statusu yoxdur; status bölgüsü {r['neg_status']}.")
    D.bullet(f"{aff('o5')} tarix 2027: hamısı eyni gündür (15.03.2027), sistem xətası.")
    D.h2("Maraqlı məsləhətlər")
    D.p(f"head(5) problem göstərmədi, sample(15, random_state=1) isə {r['sample_completed']} 'Completed' göstərdi. "
        "' Bakı '.encode() göstərdi ki, ekranda eyni görünən dəyərin baytları fərqlidir. Dublikat müştərini "
        f"silməsəydim, birləşmə +{r['dup_extra_rows']} sətir yaradardı və tamamlanmış gəlir "
        f"{az(r['dup_extra_rev'])} şişərdi.")
    D.shot("05_meslehetler.png", "sample(15), describe, unicode baytları, dublikat müştərinin təsiri")

    D.h1("7. Git tarixçəsi")
    D.p(f"İş {r['commits']} commit-də addım-addım yüklənib, hər təmizləmə addımı ayrıca commit-dir. "
        "Xam data və .venv .gitignore ilə repozitoriyadan kənarda saxlanılır.")
    D.shot("06_git.png", "git log, remote və gizlədilən fayllar")

    D.h1("Qərarlar (DECISIONS.md, qısa)")
    D.bullet(("b", "Q1: "), "generator ID-nin rəqəm hissəsi ilə işə salındı.")
    D.bullet(("b", "Q2: "), "N/A məbləğ silindi, median ilə doldurulmadı.")
    D.bullet(("b", "Q3: "), "mənfi məbləğ silindi, abs() tətbiq edilmədi.")
    D.bullet(("b", "Q4: "), f"outlier-lər (> {r['limit']:.0f}) karantinə çıxarıldı; saxlamaq, 500-ə bölmək və "
             f"IQR qaydası (Q3 + 1.5·IQR ≈ {r['iqr_limit']:.0f}) rədd edildi.")
    D.bullet(("b", "Q5: "), "kəsim 2026-12-31-dir, bugünkü tarix deyil.")
    D.bullet(("b", "Q6: "), f"müştərisi olmayan {A['left_only']} sifariş 'Naməlum' kimi saxlanıldı.")
    D.bullet(("b", "Q7: "), f"müştəri dublikatları silindi, əks halda gəlir {az(r['dup_extra_rev'])} artardı.")

    out = ROOT / f"Hefte2_{STUDENT_ID}.docx"
    D.d.save(out)
    print(f"Hazırdır: {out.name}")
    missing = [f for f in SHOTS if not (ROOT / "screenshots" / f).exists()]
    if missing:
        print(f"DİQQƏT, çatışmayan ekranlar: {', '.join(missing)}")
    if "____" in (ROOT / "REPORT.md").read_text(encoding="utf-8"):
        print("DİQQƏT: REPORT.md-də hələ '____' var. Repozitoriya üçün onu da doldurun.")


if __name__ == "__main__":
    main()

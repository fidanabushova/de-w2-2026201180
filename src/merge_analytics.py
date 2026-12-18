"""Addım 3-4: birləşdirmə (validate + indicator) və analitik cədvəllər."""
import pandas as pd

from common import CUSTOMERS, DATA, RESULTS

UNKNOWN_CITY = "Naməlum"
pd.set_option("display.width", 160)
pd.set_option("display.float_format", "{:,.2f}".format)


def merge(orders, customers):
    return orders.merge(customers[["customer_id", "city"]], on="customer_id", how="left",
                        validate="many_to_one", indicator=True)


def city_month_pivot(m):
    done = m[m["status"] == "completed"]
    return (done.assign(month=done["order_date"].dt.month)
                .pivot_table(index="city", columns="month", values="amount", aggfunc="sum", fill_value=0.0)
                .round(2))


def median_days_1st_2nd(m):
    known = m[m["_merge"] == "both"].sort_values(["customer_id", "order_date", "order_id"])
    known = known.assign(rank=known.groupby("customer_id").cumcount())
    first_two = known[known["rank"] < 2].pivot(index="customer_id", columns="rank", values="order_date")
    return (first_two[1] - first_two[0]).dt.days.dropna()


def analyze():
    """Bütün nəticələri dict kimi qaytarır (make_word.py da istifadə edir)."""
    orders = pd.read_parquet(DATA / "orders_clean.parquet")
    customers = pd.read_parquet(DATA / "customers_clean.parquet")
    r = {}
    try:
        merge(orders, pd.read_json(CUSTOMERS, lines=True))
        r["raw_merge_error"] = None
    except pd.errors.MergeError as e:
        r["raw_merge_error"] = str(e).splitlines()[0]

    m = merge(orders, customers)
    counts = m["_merge"].value_counts()
    orphans = m[m["_merge"] == "left_only"]
    r.update(both=int(counts["both"]), left_only=int(counts["left_only"]), right_only=int(counts["right_only"]),
             orphan_min=int(orphans["customer_id"].min()), orphan_max=int(orphans["customer_id"].max()),
             cust_max=int(customers["customer_id"].max()),
             orphan_rev=float(orphans.loc[orphans["status"] == "completed", "amount"].sum()), n=len(m))
    m["city"] = m["city"].fillna(UNKNOWN_CITY)
    pivot = city_month_pivot(m)
    gaps = median_days_1st_2nd(m)
    known = pivot.drop(index=UNKNOWN_CITY, errors="ignore")
    city_tot, month_tot, cell = known.sum(axis=1), pivot.sum(axis=0), known.stack()
    best_city, best_month = cell.idxmax()
    r.update(m=m, pivot=pivot, median_days=float(gaps.median()), mean_days=float(gaps.mean()), gap_n=len(gaps),
             top_city=city_tot.idxmax(), top_city_rev=float(city_tot.max()),
             top_month=int(month_tot.idxmax()), top_month_rev=float(month_tot.max()),
             top_cell=(best_city, int(best_month)), top_cell_rev=float(cell.max()),
             total=float(pivot.values.sum()))
    return r


def main():
    r = analyze()
    if r["raw_merge_error"]:
        print(f"Xam customers ilə validate='many_to_one': MergeError — {r['raw_merge_error']}")
    print(f"\nindicator: both={r['both']}, left_only={r['left_only']}, right_only={r['right_only']}")
    print(f"Müştərisi tapılmayan sifariş: {r['left_only']} ({r['left_only'] / r['n']:.2%}), customer_id aralığı "
          f"{r['orphan_min']}–{r['orphan_max']} (cədvəldə max {r['cust_max']})")
    print(f"Onların tamamlanmış gəliri: {r['orphan_rev']:,.2f}")
    r["m"].to_parquet(DATA / "orders_merged.parquet", index=False)
    r["pivot"].to_csv(RESULTS / "pivot_city_month_pandas.csv")
    print("\n(a) Şəhər x ay gəliri (yalnız completed):")
    print(r["pivot"].to_string())
    print(f"\n(b) 1-ci və 2-ci sifariş arası günlərin medianası: {r['median_days']:.1f} gün "
          f"({r['gap_n']} müştəri, orta {r['mean_days']:.1f})")
    print(f"(c) Ən gəlirli şəhər: {r['top_city']} ({r['top_city_rev']:,.2f}); ən gəlirli ay: {r['top_month']} "
          f"({r['top_month_rev']:,.2f}); ən gəlirli şəhər×ay: {r['top_cell'][0]}, ay {r['top_cell'][1]} "
          f"({r['top_cell_rev']:,.2f})")
    print(f"Ümumi tamamlanmış gəlir: {r['total']:,.2f}")


if __name__ == "__main__":
    main()

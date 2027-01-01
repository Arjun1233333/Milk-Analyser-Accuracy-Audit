"""
Milk Analyser Accuracy Audit – Task 3
Run from this folder with: python audit.py
Requires: pandas, numpy, matplotlib
"""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
CHARTS = ROOT / "charts"
CHARTS.mkdir(exist_ok=True)

# 1) Load and prepare source data
r = pd.read_csv(DATA / "qc_retests_aug_nov2026.csv")
ctrl = pd.read_csv(DATA / "lab_control_samples.csv")
analysers = pd.read_csv(DATA / "analysers.csv")
service = pd.read_csv(DATA / "analyser_service_log.csv")
vol = pd.read_csv(DATA / "centre_daily_volumes.csv")
cycles = pd.read_csv(DATA / "payment_cycles.csv")
for col in ["collected_at", "tested_at", "lab_received_at"]:
    r[col] = pd.to_datetime(r[col])
r["test_date"] = r["tested_at"].dt.strftime("%Y-%m-%d")
r["week_start"] = r["collected_at"].dt.to_period("W-SUN").apply(lambda p: p.start_time)
ctrl["test_date"] = pd.to_datetime(ctrl["test_date"]).dt.strftime("%Y-%m-%d")
ctrl["fat_control_ok"] = ctrl["measured_fat"].between(ctrl["certified_fat"] - .05, ctrl["certified_fat"] + .05)
ctrl["snf_control_ok"] = ctrl["measured_snf"].between(ctrl["certified_snf"] - .08, ctrl["certified_snf"] + .08)
r = r.merge(ctrl[["test_date", "technician", "fat_control_ok", "snf_control_ok"]],
            left_on=["test_date", "lab_tech"], right_on=["test_date", "technician"], how="left")

# 2) Apply validity rules separately for fat and SNF
r["hours_to_test"] = (r["tested_at"] - r["collected_at"]).dt.total_seconds() / 3600
r["timely"] = r["hours_to_test"] <= 24
r["cold"] = r["sample_temp_c"] <= 8.0
r["base_valid"] = r["timely"] & r["cold"]
r["fat_typing_ok"] = r["lab_fat"] <= 15
r["snf_typing_ok"] = r["lab_snf"] <= 15
r["fat_valid"] = r["base_valid"] & r["fat_control_ok"] & r["fat_typing_ok"]
r["snf_valid"] = r["base_valid"] & r["snf_control_ok"] & r["snf_typing_ok"]
r["fat_diff"] = r["centre_fat"] - r["lab_fat"]
r["snf_diff"] = r["centre_snf"] - r["lab_snf"]

# 3) Exclusions table (sequential counts; fat and SNF kept separate)
base = r[r["base_valid"]]
exclusions = pd.DataFrame([
    ["Tested more than 24 hours after collection", int((~r["timely"]).sum()), int((~r["timely"]).sum())],
    ["Sample arrived warmer than 8.0 C", int((r["timely"] & ~r["cold"]).sum()), int((r["timely"] & ~r["cold"]).sum())],
    ["Technician fat control outside 4.00 +/- 0.05", int((base["fat_control_ok"] == False).sum()), 0],
    ["Technician SNF control outside 8.50 +/- 0.08", 0, int((base["snf_control_ok"] == False).sum())],
    ["Lab fat result above 15 (typing error)", int((base["fat_control_ok"] & ~base["fat_typing_ok"]).sum()), 0],
    ["Lab SNF result above 15 (typing error)", 0, int((base["snf_control_ok"] & ~base["snf_typing_ok"]).sum())],
], columns=["reason", "fat_results_removed", "snf_results_removed"])
exclusions.to_csv(ROOT / "exclusions.csv", index=False)

def stats(df, diff_col, spread_limit, bias_limit):
    x = df[diff_col].dropna()
    n = len(x)
    if n == 0:
        return dict(n=0, bias=np.nan, ci_low=np.nan, ci_high=np.nan,
                    loa_low=np.nan, loa_high=np.nan, pct=np.nan, passed=False)
    mean = x.mean()
    sd = x.std(ddof=1)
    se = sd / np.sqrt(n)
    pct = (x.abs() <= spread_limit).mean() * 100
    return dict(n=n, bias=mean, ci_low=mean - 1.96 * se, ci_high=mean + 1.96 * se,
                loa_low=mean - 1.96 * sd, loa_high=mean + 1.96 * sd,
                pct=pct, passed=(abs(mean) <= bias_limit and pct >= 95))

# 4) Score all analysers for Aug, Sep, Oct and the last four weeks
periods = {
    "Aug": ("2026-08-01", "2026-08-31"),
    "Sep": ("2026-09-01", "2026-09-30"),
    "Oct": ("2026-10-01", "2026-10-31"),
    "Last4w": ("2026-11-02", "2026-11-29")
}
score_rows = []
for _, a in analysers.iterrows():
    row = {"analyser_id": a.analyser_id, "centre_code": a.centre_code}
    failed_months = []
    for label, (start, end) in periods.items():
        z = r[(r.analyser_id == a.analyser_id) &
              (r.collected_at >= pd.Timestamp(start)) &
              (r.collected_at < pd.Timestamp(end) + pd.Timedelta(days=1))]
        fat = stats(z[z.fat_valid], "fat_diff", .30, .10)
        snf = stats(z[z.snf_valid], "snf_diff", .40, .15)
        if label == "Last4w":
            for prefix, result in [("fat", fat), ("snf", snf)]:
                row[f"{prefix}_n_last4w"] = result["n"]
                row[f"{prefix}_bias_last4w"] = result["bias"]
                row[f"{prefix}_bias_ci95_low"] = result["ci_low"]
                row[f"{prefix}_bias_ci95_high"] = result["ci_high"]
                row[f"{prefix}_loa_low"] = result["loa_low"]
                row[f"{prefix}_loa_high"] = result["loa_high"]
                row["fat_pct_within_0_30" if prefix == "fat" else "snf_pct_within_0_40"] = result["pct"]
            last4_pass = fat["passed"] and snf["passed"]
        elif not (fat["passed"] and snf["passed"]):
            failed_months.append(label)
    row["months_failed"] = ", ".join(failed_months)
    row["status"] = "FAIL" if not last4_pass else ("WATCH" if failed_months else "PASS")
    row["note"] = {
        "A05": "Fat fault concentrated in buffalo milk after 14 Sep firmware update; cow fat and SNF remain within limits.",
        "A09": "Fat and SNF spread failures in Sep-Oct; readings stabilised after 24 Oct chamber cleaning and original tubing refit.",
        "A12": "SNF bias rose from late Sep and remains high; three scheduled calibrations were postponed."
    }.get(a.analyser_id, "")
    score_rows.append(row)
scorecard = pd.DataFrame(score_rows)
template = pd.read_csv(DATA / "scorecard_template.csv")
scorecard = scorecard[template.columns]
scorecard.to_csv(ROOT / "scorecard.csv", index=False, float_format="%.5f")

# 5) Payment impact: use affected species, fault period, daily volume and 10-day rates
vol["date"] = pd.to_datetime(vol["date"])
cycles["start_date"] = pd.to_datetime(cycles["start_date"])
cycles["end_date"] = pd.to_datetime(cycles["end_date"])
vol = vol.merge(cycles[["start_date", "end_date", "fat_rate_inr_per_kg", "snf_rate_inr_per_kg"]], how="cross")
vol = vol[(vol.date >= vol.start_date) & (vol.date <= vol.end_date)].drop(columns=["start_date", "end_date"])
faults = [
    ("A05", "fat", "buffalo", "2026-09-14", "2026-11-29", "Buffalo-only fault; both shifts affected."),
    ("A09", "fat", "all", "2026-09-07", "2026-10-24", "Spread failure; both species and shifts; net mean bias used."),
    ("A09", "snf", "all", "2026-09-07", "2026-10-24", "Spread failure; both species and shifts; net mean bias used."),
    ("A12", "snf", "all", "2026-09-28", "2026-11-29", "SNF over-reading; both species and shifts.")
]
impact_rows = []
for aid, measure, species, start, end, note in faults:
    centre = analysers.loc[analysers.analyser_id == aid, "centre_code"].iloc[0]
    q = r[(r.analyser_id == aid) & r[f"{measure}_valid"] &
          (r.collected_at >= pd.Timestamp(start)) &
          (r.collected_at < pd.Timestamp(end) + pd.Timedelta(days=1))]
    if species != "all":
        q = q[q.species == species]
    bias = q[f"{measure}_diff"].mean()
    qv = vol[(vol.centre_code == centre) & (vol.date >= pd.Timestamp(start)) & (vol.date <= pd.Timestamp(end))]
    if species != "all":
        qv = qv[qv.species == species]
    rate_col = "fat_rate_inr_per_kg" if measure == "fat" else "snf_rate_inr_per_kg"
    litres = qv.litres.sum()
    amount = (qv.litres * 1.030 * (bias / 100) * qv[rate_col]).sum()
    impact_rows.append([aid, centre, measure, species, start, end, litres, bias, amount,
                        "Farmers underpaid" if amount < 0 else "Farmers overpaid", note])
impact = pd.DataFrame(impact_rows, columns=pd.read_csv(DATA / "impact_template.csv").columns)
impact.to_csv(ROOT / "impact.csv", index=False, float_format="%.4f")

# 6) Weekly charts for every analyser not marked PASS, including service-log dates
service["date"] = pd.to_datetime(service["date"])
for aid in scorecard.loc[scorecard.status != "PASS", "analyser_id"]:
    z = r[r.analyser_id == aid]
    fig, axes = plt.subplots(2, 1, figsize=(11, 8), sharex=True)
    if aid == "A05":
        for species in ["buffalo", "cow"]:
            q = z[z.fat_valid & (z.species == species)].groupby("week_start").fat_diff.mean()
            axes[0].plot(q.index, q.values, marker="o", label=f"Fat – {species}")
        q = z[z.snf_valid].groupby("week_start").snf_diff.mean()
        axes[1].plot(q.index, q.values, marker="o", label="SNF mean difference")
        axes[0].axhline(.10, linestyle=":"); axes[0].axhline(-.10, linestyle=":")
        axes[1].axhline(.15, linestyle=":"); axes[1].axhline(-.15, linestyle=":")
        axes[0].set_title("A05 – weekly fat difference by species")
        axes[1].set_title("A05 – weekly SNF difference")
    elif aid == "A09":
        for measure, valid, diff, limit in [("fat", "fat_valid", "fat_diff", .30),
                                            ("snf", "snf_valid", "snf_diff", .40)]:
            q = z[z[valid]].groupby("week_start")[diff]
            axes[0].plot(q.mean().index, q.mean().values, marker="o", label=f"{measure.upper()} mean")
            pct = q.apply(lambda x: (x.abs() <= limit).mean() * 100)
            axes[1].plot(pct.index, pct.values, marker="o", label=f"{measure.upper()} within limit")
        axes[1].axhline(95, linestyle=":", label="95% acceptance")
        axes[1].set_ylim(0, 105)
        axes[0].set_title("A09 – weekly mean differences")
        axes[1].set_title("A09 – weekly share within spread limit (%)")
    elif aid == "A12":
        q = z[z.snf_valid].groupby("week_start").snf_diff
        axes[0].plot(q.mean().index, q.mean().values, marker="o", label="SNF mean difference")
        pct = q.apply(lambda x: (x.abs() <= .40).mean() * 100)
        axes[1].plot(pct.index, pct.values, marker="o", label="SNF within ±0.40")
        axes[0].axhline(.15, linestyle=":"); axes[0].axhline(-.15, linestyle=":")
        axes[1].axhline(95, linestyle=":", label="95% acceptance")
        axes[1].set_ylim(0, 105)
        axes[0].set_title("A12 – weekly SNF mean difference")
        axes[1].set_title("A12 – weekly SNF share within ±0.40 (%)")
    for ax in axes:
        ax.axhline(0, color="grey", linewidth=.8)
        for _, event in service[service.analyser_id == aid].iterrows():
            ax.axvline(event.date, linestyle="--", alpha=.35, linewidth=.8)
        ax.grid(True, alpha=.25)
        ax.legend(loc="best")
        ax.set_ylabel("Difference / %")
    axes[-1].set_xlabel("Week starting")
    fig.suptitle(f"{aid} – analyser audit and service events")
    fig.tight_layout()
    fig.savefig(CHARTS / f"{aid}_weekly.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

# 7) Early warning: two consecutive weeks with >=8 valid retests and a bias or spread breach
weekly = []
for aid in analysers.analyser_id:
    for measure, valid, diff, limit, bias_limit in [
        ("fat", "fat_valid", "fat_diff", .30, .10),
        ("snf", "snf_valid", "snf_diff", .40, .15)
    ]:
        z = r[(r.analyser_id == aid) & r[valid]]
        for week, group in z.groupby("week_start"):
            x = group[diff]
            if len(x) >= 8:
                bad = abs(x.mean()) > bias_limit or (x.abs() <= limit).mean() < .95
                weekly.append([aid, measure, week, len(x), bad])
weekly = pd.DataFrame(weekly, columns=["analyser_id", "measure", "week_start", "n", "bad_week"])
true_faults = {("A05", "fat"), ("A09", "fat"), ("A09", "snf"), ("A12", "snf")}
warning_rows = []
for (aid, measure), group in weekly.sort_values("week_start").groupby(["analyser_id", "measure"]):
    group = group.sort_values("week_start").reset_index(drop=True)
    for i in range(1, len(group)):
        if group.loc[i, "bad_week"] and group.loc[i-1, "bad_week"] and \
           (group.loc[i, "week_start"] - group.loc[i-1, "week_start"]).days == 7:
            if (aid, measure) in true_faults:
                warning = group.loc[i, "week_start"]
                finding = pd.Timestamp("2026-11-02")
                warning_rows.append([aid, measure, warning.date().isoformat(),
                                     finding.date().isoformat(), (finding-warning).days // 7])
            break
pd.DataFrame(warning_rows, columns=["analyser_id", "measure", "week_of_warning",
                                    "week_of_finding", "weeks_earlier"]).to_csv(
    ROOT / "early_warning.csv", index=False)

print("Finished. See scorecard.csv, impact.csv, exclusions.csv, early_warning.csv and charts/.")

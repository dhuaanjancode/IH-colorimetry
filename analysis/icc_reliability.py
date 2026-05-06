"""
icc_reliability.py
──────────────────
Intra- and inter-rater reliability analysis for IH colorimetric ROI annotations.

Computes:
  - ICC(3,1): two-way mixed-effects, absolute agreement, single measures
  - 95% CI for ICC via F-distribution
  - SEM (standard error of measurement)
  - MDC_95 (minimal detectable change at 95% confidence)
  - Bland-Altman bias and 95% limits of agreement

Usage:
  # Intra-rater (two sessions, same rater):
  python icc_reliability.py --s1 session1.csv --s2 session2.csv

  # Inter-rater (same session, two raters):
  python icc_reliability.py --s1 rater1_s1.csv --s2 rater2_s1.csv --mode inter

Reference: Koo TK, Mae MY. J Chiropr Med. 2016;15(2):155-63.
"""

import argparse
import math
import sys
import warnings
import numpy as np
import pandas as pd
from scipy import stats
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec

# ── ICC(3,1) ─────────────────────────────────────────────────────────────────

def icc_31(x, y, alpha=0.05):
    """
    Two-way mixed-effects, absolute agreement, single measures ICC(3,1).
    Returns: icc, lower_ci, upper_ci, sem, mdc95
    """
    n = len(x)
    assert len(y) == n, "Arrays must be same length"
    data = np.column_stack([x, y])  # n × 2

    grand_mean = data.mean()
    row_means  = data.mean(axis=1)
    col_means  = data.mean(axis=0)

    # Sums of squares
    SSr = 2 * np.sum((row_means - grand_mean) ** 2)          # between subjects
    SSw = np.sum((data - row_means[:, None]) ** 2)           # within subjects
    SSc = n * np.sum((col_means - grand_mean) ** 2)          # between raters/sessions
    SSe = SSw - SSc                                           # error

    df_r = n - 1
    df_c = 1          # k - 1, k=2
    df_e = df_r * df_c

    MSr = SSr / df_r
    MSe = SSe / df_e
    MSc = SSc / df_c

    k = 2  # number of raters/sessions

    icc = (MSr - MSe) / (MSr + (k - 1) * MSe + (k / n) * (MSc - MSe))

    # 95% CI (Shrout & Fleiss / McGraw & Wong)
    F_lower = stats.f.ppf(alpha / 2, df_r, df_e * 1.0)  # two-tailed
    F_upper = stats.f.ppf(1 - alpha / 2, df_r, df_e * 1.0)

    v_lower = (MSr / (MSe * F_upper) - 1) / k
    v_upper = (MSr / (MSe * F_lower) - 1) / k
    ci_lower = v_lower / (1 + v_lower)
    ci_upper = v_upper / (1 + v_upper)

    # SEM and MDC_95
    sem   = np.std(np.concatenate([x, y]), ddof=1) * math.sqrt(1 - icc)
    mdc95 = sem * math.sqrt(2) * 1.96

    return icc, max(ci_lower, 0.0), min(ci_upper, 1.0), sem, mdc95


# ── Bland-Altman ──────────────────────────────────────────────────────────────

def bland_altman(x, y):
    """Returns bias, lower LoA, upper LoA."""
    diffs = np.array(x) - np.array(y)
    bias  = diffs.mean()
    sd    = diffs.std(ddof=1)
    return bias, bias - 1.96 * sd, bias + 1.96 * sd


def rating(icc):
    if icc >= 0.90: return "Excellent"
    if icc >= 0.75: return "Good"
    if icc >= 0.50: return "Moderate"
    return "Poor"


# ── Plots ─────────────────────────────────────────────────────────────────────

METRICS   = [("EI", "Erythema Index"), ("L", "L* (lightness)"),
             ("a", "a* (redness)"),   ("b", "b* (yellow-blue)")]
COLOURS   = ["#e74c3c", "#3498db", "#2ecc71", "#9b59b6"]   # one per patient if desired

def make_ba_plot(ax, x, y, label, metric_label):
    diffs = np.array(x) - np.array(y)
    means = (np.array(x) + np.array(y)) / 2
    bias, lo, hi = bland_altman(x, y)

    ax.scatter(means, diffs, color="#2d9e75", alpha=0.8, s=40, zorder=3)
    ax.axhline(bias, color="#e74c3c", linewidth=1.5, label=f"Bias {bias:+.3f}")
    ax.axhline(hi,   color="#f39c12", linewidth=1.2, linestyle="--", label=f"+1.96SD {hi:+.3f}")
    ax.axhline(lo,   color="#f39c12", linewidth=1.2, linestyle="--", label=f"−1.96SD {lo:+.3f}")
    ax.axhline(0,    color="grey", linewidth=0.7, linestyle=":")
    ax.set_xlabel("Mean of two measurements", fontsize=9)
    ax.set_ylabel("Difference (S1 − S2)", fontsize=9)
    ax.set_title(f"Bland-Altman: {metric_label}\n({label})", fontsize=9, fontweight="bold")
    ax.legend(fontsize=7, loc="upper right")
    ax.grid(True, alpha=0.3)


def make_scatter_plot(ax, x, y, label, metric_label):
    lo = min(min(x), min(y))
    hi = max(max(x), max(y))
    ax.scatter(x, y, color="#2d9e75", alpha=0.8, s=40, zorder=3)
    ax.plot([lo, hi], [lo, hi], "k--", linewidth=0.8, label="Identity")
    ax.set_xlabel("Session 1 / Rater 1", fontsize=9)
    ax.set_ylabel("Session 2 / Rater 2", fontsize=9)
    ax.set_title(f"Scatter: {metric_label}\n({label})", fontsize=9, fontweight="bold")
    ax.legend(fontsize=7)
    ax.grid(True, alpha=0.3)


# ── Main ──────────────────────────────────────────────────────────────────────

def load_csv(path):
    df = pd.read_csv(path)
    required = {"filename", "EI", "L", "a", "b", "pixels"}
    missing  = required - set(df.columns)
    if missing:
        sys.exit(f"ERROR: {path} is missing columns: {missing}")
    return df.set_index("filename")


def main():
    parser = argparse.ArgumentParser(description="ICC reliability analysis for IH colorimetry")
    parser.add_argument("--s1",   required=True, help="CSV from session 1 / rater 1")
    parser.add_argument("--s2",   required=True, help="CSV from session 2 / rater 2")
    parser.add_argument("--mode", choices=["intra", "inter"], default="intra",
                        help="intra = same rater two sessions; inter = two raters same session")
    parser.add_argument("--out",  default=".", help="Output directory for plots and CSV")
    args = parser.parse_args()

    df1 = load_csv(args.s1)
    df2 = load_csv(args.s2)

    common = sorted(set(df1.index) & set(df2.index))
    only1  = set(df1.index) - set(df2.index)
    only2  = set(df2.index) - set(df1.index)

    print(f"\n{'='*62}")
    print(f"  IH COLORIMETRY — RELIABILITY ANALYSIS")
    print(f"  Mode: {'Intra-rater (same rater, two sessions)' if args.mode=='intra' else 'Inter-rater (two raters, same session)'}")
    print(f"{'='*62}")
    print(f"  Matched images : {len(common)}")
    if only1: print(f"  Only in S1/R1  : {sorted(only1)}")
    if only2: print(f"  Only in S2/R2  : {sorted(only2)}")

    if len(common) < 3:
        sys.exit("ERROR: fewer than 3 matched images — cannot compute ICC.")

    label = "Intra-rater" if args.mode == "intra" else "Inter-rater"
    results = []

    print(f"\n  {'Metric':6s}  {'ICC(3,1)':9s}  {'95% CI':18s}  {'SEM':8s}  {'MDC95':8s}  {'Bias':8s}  {'LoA 95%':22s}  Rating")
    print(f"  {'-'*6}  {'-'*9}  {'-'*18}  {'-'*8}  {'-'*8}  {'-'*8}  {'-'*22}  {'-'*10}")

    fig, axes = plt.subplots(4, 2, figsize=(11, 16))
    fig.suptitle(f"Reliability Analysis — {label}\n(n={len(common)} images)", fontsize=13, fontweight="bold")

    for i, (col, col_label) in enumerate(METRICS):
        x = df1.loc[common, col].astype(float).values
        y = df2.loc[common, col].astype(float).values

        icc, ci_lo, ci_hi, sem, mdc = icc_31(x, y)
        bias, loa_lo, loa_hi        = bland_altman(x, y)
        r                           = rating(icc)

        results.append({
            "comparison": label,
            "metric": col,
            "icc_31": round(icc, 3),
            "ci_lower": round(ci_lo, 3),
            "ci_upper": round(ci_hi, 3),
            "sem": round(sem, 3),
            "mdc95": round(mdc, 3),
            "bias": round(bias, 3),
            "loa_lower": round(loa_lo, 3),
            "loa_upper": round(loa_hi, 3),
            "rating": r,
            "n": len(common),
        })

        print(f"  {col:6s}  {icc:9.3f}  [{ci_lo:.3f}, {ci_hi:.3f}]     "
              f"{sem:8.3f}  {mdc:8.3f}  {bias:+8.3f}  [{loa_lo:.3f}, {loa_hi:.3f}]     {r}")

        make_scatter_plot(axes[i][0], x, y, label, col_label)
        make_ba_plot(axes[i][1], x, y, label, col_label)

    print(f"\n  Pixel counts:")
    px1 = df1.loc[common, "pixels"].astype(float)
    px2 = df2.loc[common, "pixels"].astype(float)
    print(f"  S1/R1 median={px1.median():.0f}  mean={px1.mean():.0f}  range={px1.min():.0f}–{px1.max():.0f}")
    print(f"  S2/R2 median={px2.median():.0f}  mean={px2.mean():.0f}  range={px2.min():.0f}–{px2.max():.0f}")
    print(f"  Median pixel ratio (S2/S1): {(px2/px1).median():.2f}")

    # Save outputs
    import os
    os.makedirs(args.out, exist_ok=True)
    out_prefix = os.path.join(args.out, f"reliability_{args.mode}")

    plt.tight_layout()
    plt.savefig(f"{out_prefix}_plots.png", dpi=150, bbox_inches="tight")
    print(f"\n  Plots saved: {out_prefix}_plots.png")

    results_df = pd.DataFrame(results)
    results_df.to_csv(f"{out_prefix}_results.csv", index=False)
    print(f"  Results saved: {out_prefix}_results.csv")
    print(f"{'='*62}\n")


if __name__ == "__main__":
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        main()

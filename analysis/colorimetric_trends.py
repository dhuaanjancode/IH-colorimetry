"""
colorimetric_trends.py
──────────────────────
Longitudinal colorimetric trend plots for IH treatment monitoring.

Generates a 4-panel figure (EI, a*, L*, CI) with one line per patient.
Mirrors Figure 1 in the associated manuscript.

Usage:
  python colorimetric_trends.py --data session1_rater1.csv --out docs/
"""

import argparse
import os
import re
import warnings
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker

# Patient colours — consistent with manuscript figures
PATIENT_COLOURS = {
    "SY": "#2196F3",   # blue
    "AI": "#4CAF50",   # green
    "NI": "#9C27B0",   # purple
    "AA": "#FF9800",   # orange
}
MARKERS = {"baseline": "o", "followup": "D"}


def parse_visit_months(visit_str):
    """Convert visit label to approximate months for x-axis positioning."""
    v = visit_str.strip().lower()
    if "baseline" in v:    return 0
    if "week" in v:
        m = re.search(r"(\d+)\s*week", v)
        return float(m.group(1)) / 4.33 if m else 0.25
    if "month" in v:
        m = re.search(r"(\d+)\s*month", v)
        return float(m.group(1)) if m else None
    if "year" in v:
        m = re.search(r"(\d+)\s*year", v)
        return float(m.group(1)) * 12 if m else None
    return None


def infer_visit_order(filenames):
    """
    Derive patient and approximate visit time from filename conventions like:
      T01_baseline_20230927_new.jpg
      T02_followup_20241106_followup.jpg
    Returns: dict {filename: (patient_code, approx_date)}
    """
    info = {}
    for fn in filenames:
        base = fn.lower()
        patient = re.search(r"t0*(\d+)", base)
        date    = re.search(r"(\d{8})", base)
        is_base = "baseline" in base
        pid     = f"T{patient.group(1):>02}" if patient else fn[:4]
        dt      = date.group(1) if date else "00000000"
        info[fn] = (pid, dt, is_base)
    return info


def load_and_prepare(csv_path):
    df = pd.read_csv(csv_path)
    if "filename" not in df.columns:
        raise ValueError("CSV must contain a 'filename' column")

    info = infer_visit_order(df["filename"].tolist())
    df["_patient"] = df["filename"].apply(lambda f: info[f][0])
    df["_date"]    = df["filename"].apply(lambda f: info[f][1])
    df["_base"]    = df["filename"].apply(lambda f: info[f][2])
    df = df.sort_values(["_patient", "_date"]).reset_index(drop=True)

    # Compute clearing index per patient (relative to first visit EI)
    def add_ci(grp):
        ei0 = grp.loc[grp["_base"] == True, "EI"]
        if ei0.empty:
            ei0_val = grp["EI"].iloc[0]
        else:
            ei0_val = ei0.mean()
        grp = grp.copy()
        grp["CI"] = (1 - grp["EI"] / ei0_val) * 100 if ei0_val != 0 else np.nan
        return grp

    df = df.groupby("_patient", group_keys=False).apply(add_ci)
    return df


def plot_trends(df, out_dir):
    patients = sorted(df["_patient"].unique())
    colours  = {}
    # Try to map to known patient codes; fall back to a palette
    palette  = list(PATIENT_COLOURS.values()) + ["#F44336", "#00BCD4", "#795548"]
    for i, p in enumerate(patients):
        colours[p] = palette[i % len(palette)]

    fig, axes = plt.subplots(2, 2, figsize=(12, 9), facecolor="#1a1d27")
    fig.suptitle("Longitudinal Colorimetric Trends — Topical Timolol Treatment",
                 fontsize=13, fontweight="bold", color="white", y=0.98)

    panel_defs = [
        ("EI",  "Erythema Index (EI)", False),
        ("a",   "a* — CIELab redness", False),
        ("L",   "L* — CIELab lightness", False),
        ("CI",  "Clearing Index CI (%)", True),
    ]

    for ax, (col, ylabel, is_ci) in zip(axes.flat, panel_defs):
        ax.set_facecolor("#13151f")
        ax.tick_params(colors="white", labelsize=8)
        ax.spines[["bottom", "left"]].set_color("#2a2d3a")
        ax.spines[["top", "right"]].set_visible(False)
        ax.set_xlabel("Visit order (chronological)", fontsize=9, color="#aaaaaa")
        ax.set_ylabel(ylabel, fontsize=9, color="#aaaaaa")
        ax.yaxis.label.set_color("white")
        ax.axhline(0, color="#2a2d3a", linewidth=0.8, linestyle=":")

        if is_ci:
            ax.axhline(100, color="#e24b4a", linewidth=0.8, linestyle="--",
                       label="CI = 100% (complete resolution)", alpha=0.6)

        for pid in patients:
            sub   = df[df["_patient"] == pid].sort_values("_date")
            xvals = range(len(sub))
            yvals = sub[col].values
            c     = colours[pid]

            ax.plot(xvals, yvals, color=c, linewidth=1.8, marker="D",
                    markersize=6, markerfacecolor=c, label=pid, alpha=0.9)

            # Mark baseline
            base_idx = sub["_base"].values
            if base_idx.any():
                bx = [xi for xi, b in zip(xvals, base_idx) if b]
                by = [yi for yi, b in zip(yvals, base_idx) if b]
                ax.scatter(bx, by, color=c, marker="o", s=70, zorder=5,
                           edgecolors="white", linewidths=0.7)

            # Annotate negative EI with dagger
            if col == "EI":
                for xi, yi in zip(xvals, yvals):
                    if yi < 0:
                        ax.annotate("†", (xi, yi), textcoords="offset points",
                                    xytext=(3, -10), color=c, fontsize=9)

        ax.legend(fontsize=8, facecolor="#1a1d27", edgecolor="#2a2d3a",
                  labelcolor="white", markerscale=0.8)
        ax.grid(True, color="#2a2d3a", linewidth=0.5, alpha=0.5)

    plt.tight_layout()
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "fig1_colorimetric_trends.png")
    plt.savefig(out_path, dpi=180, bbox_inches="tight", facecolor=fig.get_facecolor())
    print(f"Figure saved: {out_path}")
    plt.close()


def main():
    parser = argparse.ArgumentParser(description="Longitudinal colorimetric trend plots")
    parser.add_argument("--data", required=True, help="Annotation CSV (Rater 1, Session 1)")
    parser.add_argument("--out",  default="docs", help="Output directory for figure")
    args = parser.parse_args()

    df = load_and_prepare(args.data)
    print(f"Loaded {len(df)} rows, {df['_patient'].nunique()} patients")
    print(df[["_patient", "_date", "EI", "L", "a", "b", "CI"]].to_string(index=False))
    plot_trends(df, args.out)


if __name__ == "__main__":
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        main()

# IH-colorimetry

**Semi-automated Colorimetric Monitoring of Infantile Hemangioma Treatment Response**

A lightweight, open-source, fully offline pipeline for objective longitudinal monitoring of infantile hemangioma (IH) using routine clinical photographs. No proprietary software, no cloud upload, no reference colour patches required.

> Associated manuscript: *"Semi-automated Colorimetric Monitoring of Infantile Hemangioma Treatment Response Using Digital Photographs: A Prospective Pilot Study with Intra- and Inter-rater Reliability Assessment"* — Under Review.

---

## Contents

```
IH-colorimetry/
├── tool/
│   └── IH_annotator.html        ← The annotation tool (open in any browser)
├── analysis/
│   ├── icc_reliability.py       ← ICC(3,1), Bland-Altman, SEM, MDC analysis
│   ├── colorimetric_trends.py   ← Longitudinal EI/a*/L*/CI plots (Figure 1)
│   └── requirements.txt         ← Python dependencies
├── data/
│   └── sample/
│       ├── sample_S1_Rater1.csv ← Example annotation export (anonymised)
│       └── sample_S2_Rater1.csv ← Example re-annotation export (anonymised)
├── docs/
│   ├── fig1_colorimetric_trends.png
│   ├── fig2_reliability_analysis.png
│   └── annotation_protocol.md   ← Detailed ROI drawing protocol
└── README.md
```

---

## Quick Start

### 1. Annotation Tool

Open `tool/IH_annotator.html` directly in **Google Chrome** or **Safari** — no installation required.

On the setup screen:
1. Enter your **Rater ID** (e.g. `Rater_1`, `Dr_Smith`)
2. Select a **Session** (S1 Original / S2 Re-annotation / S3 Inter-rater)
3. Load your images — order is **automatically randomised** (Fisher-Yates) to prevent sequence memory bias
4. Click **Begin Annotation Session**

For each image:
- Click polygon vertices around the lesion boundary → **Close Polygon** → **Analyse ROI**
- The **pixel-count gate** enforces annotation quality:
  - ✅ ≤ 30,000 px — tight ROI, proceed
  - ⚠️ 30,001–80,000 px — advisory warning, check boundary
  - ❌ > 80,000 px — confirm disabled, must redraw
- Navigate with `←` / `→` arrow keys; `Ctrl+Z` to undo last point; `Esc` to clear

Export results as CSV via **Export all results CSV**. Filename format:
```
IH_annotations_{RaterID}_{Session}_{timestamp}.csv
```

### 2. Reliability Analysis

```bash
pip install -r analysis/requirements.txt
python analysis/icc_reliability.py \
    --s1 data/sample/sample_S1_Rater1.csv \
    --s2 data/sample/sample_S2_Rater1.csv
```

### 3. Trend Plots

```bash
python analysis/colorimetric_trends.py \
    --data data/sample/sample_S1_Rater1.csv \
    --out docs/
```

---

## Output CSV Format

Each exported CSV contains one row per annotated image:

| Column | Description |
|--------|-------------|
| `rater_id` | Rater identifier entered at setup |
| `session` | Session label (S1_Original, S2_ReAnnotation, S3_InterRater) |
| `image_index` | Position in randomised display order |
| `filename` | Original image filename (used as matching key across sessions) |
| `EI` | Erythema index = (R−G)/(R+G), mean across ROI pixels |
| `L` | CIELab L* (lightness), mean across ROI pixels |
| `a` | CIELab a* (red-green axis), mean across ROI pixels |
| `b` | CIELab b* (yellow-blue axis), mean across ROI pixels |
| `R_mean` | Mean 8-bit red channel value |
| `G_mean` | Mean 8-bit green channel value |
| `B_mean` | Mean 8-bit blue channel value |
| `pixels` | Number of pixels within the ROI polygon |

> **Session matching**: Always use `filename` as the primary key when merging sessions. `image_index` reflects randomised display order and will differ between sessions.

---

## Colour Metrics

**Erythema Index (EI)**
```
EI = (R − G) / (R + G)
```
Range: −1 to +1. Negative values at post-involution visits indicate ROI sampling of perilesional normal skin (green-channel predominance). EI < 0 can serve as a quantitative threshold for complete colorimetric resolution.

**CIELab (L\*, a\*, b\*)**  
Standard sRGB → XYZ → CIELab transformation (D65 illuminant, IEC 61966-2-1 gamma). Implemented in vanilla JavaScript; validated against ICC reference values.

**Clearing Index (CI)**
```
CI (%) = (1 − EIₙ / EI₀) × 100
```
CI > 100% when EI turns negative (complete involution). Negative CI indicates a transient early erythema rise above baseline.

---

## Reliability

Published results from the associated manuscript (n = 17 images, two raters, two sessions):

| Metric | Intra-rater ICC(3,1) | 95% CI | Inter-rater ICC(3,1) | 95% CI | Rating |
|--------|----------------------|--------|----------------------|--------|--------|
| EI | 0.758 | 0.449–0.905 | **0.904** | 0.755–0.964 | Good / Excellent |
| L\* | 0.969 | 0.917–0.989 | 0.943 | 0.850–0.979 | Excellent |
| a\* | 0.750 | 0.435–0.902 | 0.893 | 0.730–0.960 | Good |
| b\* | 0.966 | 0.909–0.988 | **0.990** | 0.973–0.996 | Excellent |

Thresholds: Koo & Mae (2016). J Chiropr Med.

---

## Privacy & Data Governance

- **All computation is client-side.** No pixel data, no images, no metrics leave the browser.
- The tool is fully functional without internet access — suitable for clinical environments with patient photographs containing identifiable biometric data.
- Patient photographs from the associated study are **not included** in this repository.

---

## Citation

If you use this tool or pipeline, please cite:

```
[Dhua AK, Jain VK, Goel P, Yadav DK]. Semi-automated Colorimetric Monitoring of Infantile Hemangioma 
Treatment Response Using Digital Photographs: A Prospective Pilot Study with Intra- and 
Inter-rater Reliability Assessment. [Journal] [Year]; [Volume]:[pages]. DOI: [pending]
```

---

## License

MIT License. See `LICENSE` for details.

---

## Contact

Queries regarding the annotation protocol or reliability methodology: [corresponding author email]  
Bug reports and feature requests: please open a GitHub Issue.

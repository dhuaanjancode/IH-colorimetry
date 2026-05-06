# ROI Annotation Protocol

**IH Colorimetric Pipeline — Standard Operating Procedure**  
Version 3.0 | Corresponds to manuscript methods

---

## 1. Setup

1. Open `tool/IH_annotator.html` in **Google Chrome** (recommended) or Safari. Firefox is not supported due to canvas pixel extraction limitations in some versions.
2. On the **setup screen**:
   - Enter your **Rater ID** exactly as agreed with the study coordinator (e.g. `Rater_1`, `Rater_2`). This appears in every exported CSV row.
   - Select the correct **Session**:
     - **Session 1 — Original**: first annotation of this image set
     - **Session 2 — Re-annotation**: repeat annotation ≥ 2 weeks after Session 1 (intra-rater reliability)
     - **Session 3 — Inter-rater**: annotation by an independent rater
   - Click the upload zone to select all images. **Order is automatically randomised** (Fisher-Yates shuffle); do not manually sort images before loading.
3. Click **Begin Annotation Session**.

---

## 2. What to Annotate

### Include
- The full visible extent of the **erythematous or raised lesion tissue**
- All contiguous discoloured surface — if the lesion is lobulated but confluent, include the entire surface

### Exclude
- Surrounding normal skin — even if only slightly pink
- Shadow or specular highlights on the lesion surface
- Hair, clothing, jewellery, or medical device markings crossing the lesion
- The surgical ruler or reference card if present

### Resolved lesions
- If the lesion has completely resolved clinically, place the ROI over the **anatomical site** where the lesion was, tracing an area matching the approximate original extent
- Flag this image in your annotation log

---

## 3. Drawing the Polygon

1. Ensure **Polygon mode** is selected (default)
2. Click the first point at the lesion edge
3. Continue clicking around the lesion perimeter — aim for **8–15 points**; more points on curved or irregular borders
4. When you have gone all the way around, click **Close Polygon**
5. Review the highlighted area. If it looks correct, click **Analyse ROI**
6. Check the **pixel count gate**:

| Gate | Pixels | Meaning | Action |
|------|--------|---------|--------|
| ✅ Green | ≤ 30,000 | Tight ROI | Proceed |
| ⚠️ Amber | 30,001–80,000 | May be too loose | Review boundary; can still confirm |
| ❌ Red | > 80,000 | Too large | **Must redraw** — confirm is disabled |

> **Rule of thumb**: Most facial IH in this cohort fall in the 1,000–15,000 pixel range. If your ROI is >30,000 px, you have very likely included perilesional skin.

7. If the boundary is correct, the result is automatically recorded. Navigate to the next image with the **→** button or `→` arrow key.

---

## 4. Correcting a ROI

- **Undo last point**: `Ctrl+Z` or the ↩ button (polygon mode only)
- **Clear and restart**: `Esc` or the **Clear** button — this discards the current in-progress polygon but does not erase already-confirmed results
- **Overwrite a confirmed result**: navigate back to the image and redraw — confirming a new ROI replaces the previous one

---

## 5. Rectangle Mode

Rectangle mode (drag to draw) is available for very regular, elliptical lesions. Use polygon mode by default for all irregular, lobulated, or partially resolved lesions.

---

## 6. Exporting

- Click **Export all results CSV** at any point to download results so far
- The filename format is: `IH_annotations_{RaterID}_{Session}_{timestamp}.csv`
- Export again at the end of the session to ensure all annotations are captured
- **Do not rename the exported file** — the filename encodes session metadata

---

## 7. Common Errors and How to Avoid Them

| Error | How to recognise | Prevention |
|-------|-----------------|------------|
| Perilesional skin included | ROI > 30,000 px; amber/red gate | Trace tighter; use more polygon points at boundary |
| Specular highlight included | Bright white patch within polygon | Exclude bright specular zones; accept slight undertracing |
| Hair crossing lesion | Dark streaks in sampled area | Trace around hair where possible |
| Wrong image annotated | Filename mismatch in CSV | Always verify filename in info bar before tracing |
| Sequence memory bias | Same image order across sessions | Image order is re-randomised at each session — do not pre-sort |

---

## 8. Quality Thresholds

- **Minimum ROI pixels**: 1,500 px recommended; images with < 1,500 px should be flagged as low-confidence and excluded from primary reliability analysis if possible (re-photograph at closer working distance)
- **Maximum ROI pixels**: 80,000 px hard limit (enforced by tool)
- **Polygon points**: minimum 5, recommended 8–15

---

## 9. Session Record

Annotators should log the following for each session:

| Field | Example |
|-------|---------|
| Rater ID | Rater_1 |
| Session | S2_ReAnnotation |
| Date | 2026-05-06 |
| Start time | 09:15 |
| End time | 10:02 |
| Images annotated | 17 / 17 |
| Gate violations (amber) | 2 |
| Gate violations (red, redrawn) | 0 |
| Notes | Image T04_followup_20250219 — lesion partially obscured by shadow; traced visible erythema only |

---

*For queries, open a GitHub Issue or contact the corresponding author.*

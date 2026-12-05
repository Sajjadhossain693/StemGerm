# Stemgerm

AI Safety & Quality Control Workspace for Stem Cell & IVG Therapies (Streamlit).

Stemgerm scores every sample or tracked cell for **Proliferation / Growth (0–100%)** and
**Tumorigenicity / Cancer Risk (0–100%)**, then ranks candidates so the lowest-risk ones go first.

> **Research & QC Screening Only (Not for Direct Clinical Diagnosis).** The Mock Diagnostic Engine
> is a transparent, knowledge-based heuristic, not a trained or validated model. Presets and the
> offline GEO fallback are synthetic. This notice is printed on every report, CSV, JSON and QR payload.

## Run

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/streamlit run app.py
```

Tests: `.venv/bin/pip install pytest && .venv/bin/python -m pytest -q tests`
(predictor unit tests, robustness / fallback tests and Streamlit `AppTest` smoke tests for both apps;
no network needed).

Longevity sub-app: `cd longevity && ../.venv/bin/streamlit run app.py`

Environment variables:

| Variable | Effect |
|---|---|
| `STEMGERM_CACHE` | GEO download cache folder (default `~/.cache/stemgerm/geo`) |
| `STEMGERM_OFFLINE=1` | Never contact NCBI; suggested accessions load the bundled offline fallback |

## Architecture

```
app.py                  page flow: top bar, hero, workspace, tabs, report, footer
predictor.py            parsing, normalisation, scoring, GEO loader + fallback, presets, exports
ui/tokens.py            colour tokens shared by Python-built HTML and charts
ui/theme_css.py         loads ui/css/{base,components,stitch}.css in order
ui/state.py             session-state defaults and callbacks (presets, upload, GEO fetch)
ui/charts.py            Plotly figures (shared layout, 600 ms transitions)
ui/components/          cards, gauge (risk gauge, score ring, z-bars, pathway bars), landing, header
static/fonts/           Plus Jakarta Sans + JetBrains Mono (woff2, SIL OFL), served by Streamlit
longevity/              standalone demo dashboard using the same fonts and tokens
tests/                  pytest suite
```

## Demo presets

One click loads data, cell line and assay together (workspace row, **Data & presets** menu, empty state):

| Preset | What it shows |
|---|---|
| Normal stem cell | 3 hESC/iPSC lines, full panel (High confidence); one late-passage line drifts to Review/Exclude |
| High-risk CSC | 3 cancer stem-cell samples; all Exclude |
| Partial / missing markers | 6 markers removed (8/12 core markers, Moderate confidence); scoring still runs |
| Multi-sample batch | 8 lines for the Candidate Cell Shortlisting card and comparison views |

## Missing Marker Guard and confidence

Absent markers are imputed at the reference median (z = 0), listed in a warning, and reflected in a
coverage chip: ≥ 90% High, ≥ 60% Moderate, ≥ 35% Low, otherwise Insufficient. Only Advance-band
candidates with High or Moderate confidence are shortlisted. Empty, header-only, corrupted-gzip or
marker-less files raise a readable message instead of crashing.

The earlier dark OncoStem build is kept in `archive/oncostem_dark/`. A separate demo app,
Longevity, lives in `longevity/` (see its README).

## What's on the page

| Section | What it shows |
|---|---|
| Header and vision banner | Brand, subtitle and the IVG safety mission |
| Cell line and assay selectors | hESC/iPSC, MSC, CSCs, PGCLCs; Bulk RNA-seq, scRNA-seq, live-cell image tracking |
| Sidebar | CSV upload, NCBI GEO accession loader, presets, CSV template, scoring engine |
| Missing marker guard | Badge listing absent markers; scoring continues with the rest |
| Safety scores | Two gauges, risk band, Advance / Review / Exclude decision, rank |
| Biomarker panel | Pluripotency, proliferation, oncogenes & suppressors, Wnt & Notch (plus germline for PGCLCs) |
| Analysis tabs | Expression vs control, pathway radar (Wnt, Notch, MYC), sample comparison matrix + grouped bars + z-score heatmap, candidate ranking, single-cell view, data table |
| Certificate and export | MD5 signature in a QR code, printable diagnostic report, CSV / JSON / HTML / PNG downloads |

## NCBI GEO accessions

`fetch_ncbi_accession_data(accession_id)` reads the series' supplementary tables, or per-sample
tables listed in its RAW archive, keeps the marker genes, converts counts to CPM, and pools
single cells into pseudobulk groups. Results are cached in `~/.cache/stemgerm/geo`
(override with `STEMGERM_CACHE`).

| Accession | What Stemgerm reads |
|---|---|
| GSE75748 | H1/H9 hESC and derived lineages; bulk table (bulk) or 1,018-cell table (scRNA-seq) |
| GSE36552 | 124 single-cell RPKM files from human embryos and hESCs, averaged per stage |
| GSE157475 | 5,000-cell hPSC → hPGCLC time course, pooled per time point |
| GSE140021 | Per-sample hPGCLC count matrices (first 150 MB of samples) |
| GSE205611 | Only R `.rds` objects: Stemgerm explains this and asks for a CSV export |

First downloads take from a few seconds to about three minutes. Network calls retry twice, and a corrupt
cache entry is re-downloaded. If NCBI cannot be reached (or `STEMGERM_OFFLINE=1`), the five accessions
above load a small **offline fallback** dataset shaped like the series; the page labels it
"offline fallback" and the data are not real GEO measurements. Other accessions show an error instead
of being silently replaced.

## Input files

**Bulk RNA-seq:** gene symbols as rows and one column per sample (or the transpose). Raw counts/TPM
get log2(x+1); log2 CPM/TPM is used as is. Aliases such as `OCT4`, `Ki-67`, `c-Myc`, `p53`, `BLIMP1` work.

**scRNA-seq:** a UMI count matrix, genes x cells or cells x genes, pooled to log2 CPM.

**Live-cell image tracking:** either one row per track with `cell_area_um2`, `area_growth_pct_h`,
`doubling_time_h`, `nc_ratio`, `nuclear_intensity`, `intensity_cv`, `migration_speed_um_h`,
`circularity`; or one row per track per frame (`track_id`, `time_h`, `area`, `nuclear_intensity`,
`x`, `y`), from which growth, doubling time, intensity variation, speed and spatial spread (radius of
gyration) are derived. Segmentation exports work too: `segmented_area`, `mean_intensity`,
`spatial_spread` and similar headers are mapped automatically. Files may be CSV, TSV, semicolon-separated
or `.gz`, with or without a BOM or `#` comment lines.

Download a template for the selected assay from the sidebar.

## References and scoring

| Cell line | Reference |
|---|---|
| hESC / iPSC | Mean of H1 and H9 bulk RNA-seq, GSE75748 |
| MSC | Fibroblast (HFF) profile in GSE75748, used as an MSC proxy |
| CSCs | Healthy hESC/iPSC reference |
| PGCLCs | Sorted day-3.5 hPGCLCs, GSE157475 (10x pseudobulk) |

Markers are z-scored against the reference. Risk rises with MYC/BCL2, proliferation, Wnt and Notch
activity, and loss of TP53/CDKN2A/PTEN. MSCs also count pluripotency re-activation. PGCLCs count
residual SOX2 (left-over hPSCs, the teratoma source) and weak germline identity. Imaging baselines are
indicative values; replace them in `predictor.IMAGING_BASELINE` with your lab's own.

Bands: below 35% Safe Growth (Advance), 35–65% Moderate (Review), above 65% High Risk (Exclude).

## Plugging in a trained model

Choose **Trained Model (.pkl / .json)** in the sidebar and give the file path.

* `.pkl` / `.joblib`: an estimator whose `predict(X)` returns `(n, 2)` = `[proliferation, risk]` on a
  0–100 or 0–1 scale. `X` holds z-scores with columns `predictor.PANEL_GENES` (RNA-seq) or
  `predictor.IMAGING_KEYS` (tracking), or the estimator's `feature_names_in_`.
  `{"model": est, "feature_order": [...]}` dicts work too. Only load pickles you trust.
* `.json`: `{"feature_order": [...], "proliferation": {"intercept": b, "coef": [...]}, "risk": {...}}`.

If the file is missing or does not fit the data, the mock engine is used and the page says so.
The status chip next to the sample picker shows which engine scored the data (fallback mock engine
or trained model) and `analyse_csv(...)["model_status"]` carries the same information.

## UI

Minimalist clinical-genomics theme: white / `#F8FAFC` surfaces, 1px `#E2E8F0` borders, teal `#0D9488`
and emerald `#059669` accents, semantic green / amber / red for risk, Plus Jakarta Sans and JetBrains
Mono (self-hosted in `static/fonts`, SIL OFL, configured in `.streamlit/config.toml`).

* Tumorigenicity risk gauge (banded semicircle, sweeping arc and needle) and proliferation score ring.
* Biomarker alert cards with centred z-score bars; pathway activity bars with the control level marked.
* Candidate Cell Shortlisting card (Advance / Review / Exclude counts, meter, reasons, CSV export).
* `ui/css/stitch.css` holds the design layer and loads after `base.css` / `components.css`.
* `ui/components/landing.py` has the top bar, hero, lower sections and a small interaction script
  (scroll reveal, count-up numbers, card spotlight, hero tilt, smooth in-page navigation, active nav link).
* All motion is CSS-only where possible and is switched off under `prefers-reduced-motion`; the resting
  state always shows the final value, so screenshots and prints are correct.

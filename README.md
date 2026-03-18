# Carbon Credit Quality Scorer

A Python data pipeline that scores and ranks real carbon offset projects
from the Verra VCS public registry — built to address the transparency
gap in voluntary carbon markets.

![Python](https://img.shields.io/badge/Python-3.13-blue)
![Pandas](https://img.shields.io/badge/Pandas-2.2.3-darkblue)
![NumPy](https://img.shields.io/badge/NumPy-2.1.0-013243)
![License](https://img.shields.io/badge/License-MIT-green)

---

## Why I Built This

The voluntary carbon market has a quality problem. Two credits both
labelled "1 tonne of CO₂ avoided" can be completely different in
real-world impact — one from a rigorously verified 2023 forestry
project, another from a 2009 efficiency project using a methodology
now considered unreliable. Buyers have no free, systematic tool to
evaluate credit quality before purchasing.

This project is my attempt to build one using publicly available data.

---

## What It Does

Ingests 1,165 real carbon projects from India's Verra VCS registry,
cleans them through a nine-step pipeline, scores each project across
four quality dimensions using a NumPy weighted scoring engine, and
outputs a colour-coded Excel report ranking every project
Gold, Silver, or Bronze.

---

## Results

| Grade | Count | Percentage | Score Range |
|---|---|---|---|
| 🥇 Gold | 261 | 22% | 70.00 – 88.35 |
| 🥈 Silver | 706 | 61% | 45.00 – 69.99 |
| 🥉 Bronze | 198 | 17% | 32.90 – 44.99 |

**Mean:** 59.96 &nbsp;·&nbsp; **Std deviation:** 12.08
&nbsp;·&nbsp; **Best project:** 88.35

> The std deviation of 12.08 confirms the engine genuinely
> discriminates between quality tiers rather than clustering
> scores around the mean.

The highest scoring project was the **Panna Afforestation and
Reforestation Project** (VM0047 · Active · vintage 2023)
with a composite score of **88.35 / 100**.

---

## Scoring Dimensions

Each project is evaluated across four dimensions and combined
into a weighted composite score out of 100.

| Dimension | Weight | How Scored |
|---|---|---|
| Methodology risk | 30% | Hand-built lookup table mapping each VCS methodology code to a risk tier and numeric score |
| Vintage year | 25% | More recent crediting start date = higher score. Last 3 years = 95, pre-2005 = 15 |
| Project status | 25% | Active = 100, Pending = 50, Inactive = 10 |
| Project type | 20% | Forestry = 78, Renewable = 65, Agriculture = 62, Waste = 60, Transport = 45 |

**Grade thresholds:** Gold ≥ 70 · Silver ≥ 45 · Bronze < 45

Methodology weighs heaviest (30%) because it determines how carbon
savings are calculated and verified — a flawed methodology means
the claimed savings may not be real regardless of other factors.

---

## Pipeline Architecture
```
data/raw/allprojects.csv
        │
        ▼
  [ ingest.py ]  →  Inspect shape, dtypes, nulls, value distributions
        │
        ▼
  [ clean.py  ]  →  9-step cleaning pipeline
        │              drop unusable columns · rename to snake_case
        │              fill nulls · parse dates · extract vintage year
        │              clean project type · simplify 16 statuses to 3
        │              convert number strings to float
        ▼
  [ score.py  ]  →  NumPy weighted scoring engine
        │              merge methodology lookup table (left join)
        │              compute 4 sub-scores · assemble score matrix
        │              np.average with weights · np.clip to [0,100]
        │              assign Gold/Silver/Bronze · rank within type
        ▼
  [ report.py ]  →  Excel output with openpyxl formatting
        │              colour-coded rows per grade · frozen header
        │              auto-sized columns · summary sheet
        ▼
outputs/carbon_credit_quality_report.xlsx
```

---

## Project Structure
```
carbon-credit-quality-scorer/
│
├── data/
│   ├── raw/               # Verra CSV — not tracked by Git
│   ├── processed/         # cleaned_projects.csv from clean.py
│   └── reference/         # methodology_tiers.csv — risk lookup table
│
├── src/
│   ├── ingest.py          # Raw data exploration and inspection
│   ├── clean.py           # 9-step cleaning pipeline
│   ├── score.py           # NumPy weighted scoring engine
│   └── report.py          # Excel report with openpyxl formatting
│
├── outputs/               # Final Excel report — not tracked by Git
├── main.py                # Runs the full pipeline end to end
├── requirements.txt       # Pinned dependencies
└── .gitignore
```

---

## How to Run

**1. Clone the repository**
```bash
git clone https://github.com/VrajGujrathi/carbon-credit-quality-scorer.git
cd carbon-credit-quality-scorer
```

**2. Create and activate a virtual environment**
```bash
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # Mac / Linux
```

**3. Install dependencies**
```bash
pip install -r requirements.txt
```

**4. Download the data**

Go to [Verra Registry](https://registry.verra.org/app/search/VCS)
→ filter Country = India → Export → save as `data/raw/allprojects.csv`

**5. Run the full pipeline**
```bash
python main.py
```

Output: `outputs/carbon_credit_quality_report.xlsx`

---

## Tech Stack

| Tool | Version | Purpose |
|---|---|---|
| Python | 3.13 | Pipeline orchestration and scoring logic |
| Pandas | 2.2.3 | Ingestion, cleaning, merging, transformation |
| NumPy | 2.1.0 | Vectorized scoring — `np.average`, `np.where`, `np.select`, `np.clip` |
| openpyxl | 3.1.2 | Excel formatting — colours, fonts, borders, multiple sheets |
| Git | — | Version control with incremental commits per pipeline stage |

---

## What I Learned

- Designed a modular data pipeline following the single responsibility
  principle — each function does exactly one job, takes a DataFrame in,
  and returns a transformed DataFrame out

- Applied boolean indexing and chained string operations on real messy
  data — `.str.split(';').str[0].str.strip()` to extract primary project
  type from semicolon-separated multi-value fields

- Used `pd.merge()` with a left join to attach a hand-built reference
  lookup table to the main dataset — understanding why left vs inner join
  matters when not all methodology codes have a matching tier entry

- Built a NumPy vectorized scoring engine using `np.select()` for
  multi-condition assignment, `np.column_stack()` to assemble a 2D score
  matrix, and `np.average()` with a custom weights array — avoiding Python
  loops entirely for performance

- Applied `np.clip()` to bound composite scores and `df.groupby().rank()`
  to produce independent rankings within each project type category

- Handled real-world data quality issues — 82% null columns dropped, mixed
  date formats coerced with `pd.to_datetime(errors='coerce')`,
  comma-formatted number strings converted with `pd.to_numeric()` after
  `.str.replace()`

- Used `openpyxl` post-processing on a pandas-generated Excel file —
  applying `PatternFill`, `Font`, `Border`, and `Alignment` per cell,
  auto-sizing columns by iterating character lengths, and freezing the
  header pane

- Structured the project with a virtual environment, pinned dependencies
  in `requirements.txt`, a `.gitignore` separating code from data and
  generated outputs, and incremental Git commits at each pipeline milestone

---

## Honest Assessment

**What works well**
- Scores are statistically meaningful — std deviation of 12.08 confirms
  the engine genuinely separates quality tiers
- Lookup table design means risk tiers can be updated without touching
  any code — data and logic are cleanly separated
- Pipeline is modular — each stage can be tested, replaced, or extended
  independently

**Current limitations**
- Methodology lookup table covers 28 codes — projects with unlisted
  methodologies receive a default score of 50, which may over or
  underestimate their true quality
- Scoring weights (30/25/25/20) are based on domain reasoning, not
  statistical optimisation — a future version could derive weights from
  historical price or expert survey data
- No permanence or additionality scoring — two of the most important
  dimensions of credit quality are not yet captured
- Dataset filtered to India only — global patterns may differ,
  particularly for REDD+ projects in South America and Africa

**Future scope**
- Integrate World Bank API and Global Forest Watch satellite data to
  cross-check claimed baselines against independently measured
  deforestation rates — moving from self-reported to externally
  verified scoring
- Add permanence dimension — crediting period length as a proxy for
  long-term carbon storage reliability
- Train a regression model on historical credit prices to derive
  data-driven scoring weights rather than manually assigned ones
- Build a Streamlit web interface so ESG analysts and procurement
  teams can upload their own registry CSV and get scores without
  running Python
- Expand methodology lookup table to cover all 200+ VCS methodologies
  using Verra's public methodology documentation

---

## Data Source

[Verra VCS Registry](https://registry.verra.org) — publicly available.
No API key required. 1,165 projects from India, downloaded March 2026.

---

## What's Next

This is Phase 1 of a three-part Carbon Market Intelligence Platform.

**Phase 2 — Verification Data Auditor**
Cross-check Verra baseline claims against World Bank emissions API
and Global Forest Watch satellite data using z-score anomaly detection.

**Phase 3 — Corporate Claims Verifier**
Validate net-zero press releases against actual retirement records
in the Verra public registry using fuzzy string matching and
graph traversal.

---

*Built by Vraj Gujrathi*
# Tech Vendor Market Share & Growth Analysis

A portfolio project demonstrating the skills named in market-research/data-analyst job descriptions: Advanced Excel (pivot tables, VLOOKUP, data validation), quantitative market sizing, growth-rate analysis, and reconciling data from disparate public sources — applied to quarterly cloud-infrastructure revenue for AWS, Microsoft Azure, Google Cloud, Oracle Cloud, and IBM Cloud (Q1 2024–Q4 2025).

**The business problem this simulates:** cloud vendor revenue isn't published anywhere as one clean, comparable dataset — it's buried across 5 companies' filings, each disclosed differently, some only as growth percentages with no dollar figure at all. This project's real work is reconciling that inconsistency into one honest, defensible model — verifying every number against a primary source, and clearly flagging the one vendor where that verification couldn't be completed, rather than presenting a falsely clean answer. See `docs/project_brief.md` → "Business use case" for the full reasoning behind that approach.

## Status: 🟢 Complete

The workbook is fully built (424 formulas, 0 errors), populated with real revenue data, and every figure has been checked against a saved primary-source document — with one disclosed exception (IBM's dollar base can't be traced to a real filing; see below). Two real bugs and two real numeric errors were found during review and fixed. Full detail in `docs/findings.md`.

**If you're picking this project back up after time away, read in this order:**
1. This file (orientation)
2. `docs/findings.md` (what was wrong, what got fixed, what's still an open question — especially the IBM caveat)
3. `data/README.md` (what evidence backs each number)
4. `docs/project_brief.md` (original design rationale — why this project, why these vendors)

## Folder structure

```
Vendor_Market_Analysis_Project/
├── README.md                    <- you are here
├── requirements.txt             <- Python dependencies for scripts/
├── .gitignore
├── vendor_market_analysis.xlsx  <- the deliverable
├── docs/
│   ├── project_brief.md         <- original design & business use case
│   ├── findings.md              <- every issue found + fixed, and why
│   └── research_checklist.md    <- task checklist (what's done/left)
├── data/
│   ├── README.md                <- evidence-to-source mapping
│   └── raw/
│       ├── aws/
│       ├── google_cloud/
│       ├── microsoft_azure/
│       ├── oracle_cloud/
│       └── ibm_cloud/
└── scripts/
    └── verify_raw_data.py       <- automated evidence-vs-sheet verification
```

| Path | What it is |
|---|---|
| `vendor_market_analysis.xlsx` | The deliverable — 7-tab workbook (README, Sources, Raw_Data, Vendor_Dimension, Analysis, Pivot_Chart, Summary) |
| `requirements.txt` | Python packages needed to run `scripts/verify_raw_data.py` (`openpyxl`, `pdfplumber`) — install with `pip install -r requirements.txt` |
| `.gitignore` | Excludes Python cache files, Excel lock files, OS junk, and the harness-local `.claude/` folder from version control |
| `docs/project_brief.md` | Original design: business use case, objective, vendor choice, workbook structure, skills mapping |
| `docs/findings.md` | **Start here for "what happened."** Every data-quality issue found after the initial build, and how it was resolved |
| `docs/research_checklist.md` | Task checklist — what's done, what's left (just the workbook upload) |
| `data/raw/<vendor_slug>/` | Real primary-source documents (SEC filings, earnings releases) backing every number — see `data/README.md` for the file-to-source mapping |
| `scripts/verify_raw_data.py` | Verification pipeline — checks `Raw_Data` against `data/raw/` automatically. See "Updating this project" below |

## The one open issue

**IBM Cloud's revenue figures are unverified estimates**, not directly reported numbers. IBM never discloses Red Hat/Hybrid Cloud revenue as a dollar amount in any filing — only as a growth percentage. This is disclosed everywhere it matters in the workbook (Sources, Raw_Data notes, Vendor_Dimension, Summary). See `docs/findings.md` #6 before presenting this project if you want to speak to it accurately.

## Updating this project (the workflow to follow going forward)

There is exactly one process for adding a new quarter or re-checking an existing one. Don't hand-edit `Raw_Data` without running this first:

1. **Get the evidence.** Save the vendor's real earnings-release document into `data/raw/<vendor_slug>/` (vendor slugs: `aws`, `google_cloud`, `microsoft_azure`, `oracle_cloud`, `ibm_cloud`), following the existing naming pattern (all lowercase, underscore-separated): `s<sourceid>_<vendor_slug>_q<n>_<year>_<doctype>.<pdf|html>` — e.g. `s1_aws_q1_2026_8k_ex99-1_earnings_release.pdf`.
2. **Run the pipeline:** `python scripts/verify_raw_data.py`. It extracts that quarter's figure from every file using a documented per-vendor rule and compares it to `Raw_Data`, printing MATCH / MISMATCH / NO FIGURE DISCLOSED / EXTRACTION FAILED for every row.
3. **Only MISMATCH rows need action.** Open the flagged file, confirm the number yourself, then update the cell in `Raw_Data` by hand. The pipeline only reports — it never writes to the workbook, so nothing gets silently overwritten.
4. **Two permanent, expected exceptions**, not bugs: IBM will always show "NO FIGURE DISCLOSED" (see "The one open issue" above), and AWS Q4 2025 will show "EXTRACTION FAILED" until its evidence file (currently a slide deck) is replaced with the real earnings-release document.

This closes the loop: **real document → automated extraction → automated comparison → human decides whether to correct.** No number should enter `Raw_Data` without a matching file in `data/raw/` and a clean row in this report.

## Quick start (finishing touches)

1. Open `vendor_market_analysis.xlsx` → read the `README` tab inside the workbook
2. Upload the finished workbook to GitHub or your portfolio site when ready — the only item left on `docs/research_checklist.md`

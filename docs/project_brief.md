# Project Brief: Tech Vendor Market Share & Growth Analysis

> This file documents the *original design* — why this project exists, why these vendors, how the workbook is structured. For current status and what's changed since, see `../README.md`. For the specific data-quality issues found and fixed after the initial build, see `findings.md`.

## Business use case

**Who this simulates:** a market-research/competitive-intelligence analyst, an investor tracking cloud infrastructure exposure, or a corporate strategy team deciding which cloud vendor to deepen a partnership with — anyone who needs a defensible view of who's winning in cloud infrastructure without a paid subscription to Gartner or Synergy Research.

**The actual business problem:** cloud vendor revenue is not published anywhere as one clean, comparable dataset. It's buried inside 5 different public companies' quarterly filings, each disclosed differently — AWS and Google Cloud report it as a clean standalone segment, Microsoft only discloses a broader "Intelligent Cloud" bundle, Oracle's fiscal year is offset from the calendar and its disclosure format changed mid-series, and IBM discloses growth rates but never a dollar figure at all. Anyone who wants to answer "who's gaining share, how fast, and can I trust the number" has to reconcile these inconsistent, partially-estimated sources into one model — and be honest about where the reconciliation is solid versus where it's a best effort.

**How that problem was actually solved, in logical order (this is the order that matters, not just the list):**

1. **Pick a comparable set.** Choose vendors that each disclose *some* form of cloud revenue quarterly, even if not identically — a smaller, honestly-comparable set beats a larger one where half the entries are apples-to-oranges.
2. **Build a data model that can hold inconsistency.** A fact table (`Raw_Data`) separate from a dimension table (`Vendor_Dimension`), with a Notes/Source ID column on every row specifically so a caveat has somewhere to live — because real cross-company data is never uniformly clean, and a model that assumes it is will hide that fact rather than surface it.
3. **Never trust a number just because it's already in the model.** This was the largest share of the actual work: re-deriving every one of the 40 figures from a saved primary document instead of accepting it because it looked plausible or was already sitting in a cell.
4. **When sourcing can't be confirmed, say so — don't guess and don't hide it.** The IBM finding is the clearest example: rather than deleting IBM or inventing a replacement number, the honest answer ("unverified estimate, here's exactly why") is preserved and flagged everywhere it's used. A business decision built on a silently-wrong number is worse than one built on an admitted unknown.
5. **Turn verification into infrastructure, not a one-time favor.** Competitive intelligence is a recurring need — next quarter's numbers need the same scrutiny this quarter's got. `../scripts/verify_raw_data.py` exists so that re-checking is a command, not a redo of this entire investigation.
6. **Only then, write the insights.** Market share shifts, growth leaders, forward-looking signals — generated last, after the data underneath them was trustworthy, because an insight built on unverified data is worse than no insight.

**Why the order matters:** verifying the data happens *before* writing insights, and building the reusable pipeline happens *before* calling the project finished. That's not incidental — insight quality is capped by data quality, and a report that's correct once is worth less than a process that stays correct, because whoever asked for this analysis will ask for it again next quarter.

## Objective
Build a market-sizing and vendor-performance analysis for one tech sub-sector, using only public data, that demonstrates: Advanced Excel, quantitative analysis, growth-rate calculation, and data reconciliation from multiple sources — the core skills named in market-research analyst job descriptions.

## Sub-sector chosen: Cloud Infrastructure
5 vendors: AWS, Microsoft Azure, Google Cloud, Oracle Cloud, IBM Cloud
Why: revenue is disclosed quarterly (via 10-Q/10-K or earnings releases), well-documented M&A history, clean comparison set.

## Data sources (the "reconcile from disparate sources" skill)
- Company investor relations pages (quarterly earnings releases, 10-Q/10-K for US-listed firms)
- Press releases for major product launches or acquisitions
- Public market-research summaries (Synergy Research, Statista free snapshots) for cross-checking numbers — treat as "analyst estimates"
- Wikipedia/company pages for parent-subsidiary and M&A history

Document where every number comes from in the `Sources` tab — this alone demonstrates data reconciliation rigor to an assessor.

## Workbook structure (7 tabs)

**README** — usage instructions and color key (blue = input, black = formula, green = cross-sheet link, yellow = estimated/interpolated figure — see the workbook's own README tab; this key was repurposed after the workbook was populated, since "placeholder to replace" no longer applied)

**Sources** — every data source logged: Source ID, Vendor, Document Type, Period, Publisher, URL, Date Accessed, Notes

**Raw_Data (fact table)** — Vendor | Year | Quarter | Period Label | Revenue ($M) | Source ID | Notes | Lookup Key | Parent Company (VLOOKUP)
- Dropdown data validation on Vendor column
- Working VLOOKUP pulling Parent Company from Vendor_Dimension

**Vendor_Dimension (dimension table)** — Vendor | Parent Company | Founded | HQ | Key Acquisitions (last 3 yrs) | Notes
- This directly demonstrates "model relationships between vendors, products, M&A activity, and parent/subsidiary corporate structures"

**Analysis** — Vendor | Year | Quarter | Period Label | Revenue ($M) | YoY Growth % | Market Share %
- Revenue pulled via INDEX/MATCH against Raw_Data
- YoY growth calculated within each vendor's own quarterly block (not across vendors)
- Market share = vendor revenue / total revenue across all vendors that quarter
- Data completeness check using COUNT/COUNTIF logic — flags missing data automatically

**Pivot_Chart** — pivot-style summary table (SUMIFS-driven) + bar chart (revenue by vendor over time) + line chart (market share trend)

**Summary** — 5 written insight bullets, based on the real data (see `findings.md` — one of these needed a correction after review)

## Skills this project demonstrates (mapped to typical JD language)

| JD skill | Where it's demonstrated |
|---|---|
| Advanced Excel | Pivot-style tables, VLOOKUP, INDEX/MATCH, data validation, COUNT |
| Market sizing / growth rates | Analysis tab YoY growth, Pivot_Chart charts |
| Vendor performance | Market share calculations across 5 vendors |
| Reconcile disparate sources | Sources tab + Notes fields flagging estimation/ambiguity |
| Fact/dimension tables | Raw_Data (fact) + Vendor_Dimension (dimension) |
| M&A / parent-subsidiary modelling | Vendor_Dimension tab |
| Data validation | Dropdown on Vendor column in Raw_Data |
| Attention to data quality | Completeness check formula in Analysis tab |

## Formula notes
- XLOOKUP was intentionally swapped for INDEX/MATCH because the recalculation environment (LibreOffice 24.2) doesn't yet support XLOOKUP. In real Excel 365, you can use:
  `=XLOOKUP(A5&"|"&D5,Raw_Data!$H$5:$H$44,Raw_Data!$E$5:$E$44)`
  in place of the INDEX/MATCH formula in Analysis!E, if you want XLOOKUP specifically in your evidence.
- All 423 formulas were tested and verified to calculate with zero errors before delivery.

## Known limitation (be upfront about this if asked in an interview)
All 5 vendors' revenue figures are real and have been checked against saved primary-source filings (see `../data/README.md`), with one exception: **IBM Cloud's dollar figures could not be traced to any real IBM disclosure** — IBM only ever reports Red Hat/Hybrid Cloud as a growth percentage, never a dollar amount. This is documented plainly throughout the workbook (Sources, Raw_Data, Vendor_Dimension, Summary) rather than hidden. See `findings.md` #6 for the full explanation. Every other data-quality issue found during review (a wrong Summary insight, 2 broken charts, 3 mislabeled Oracle quarters, 1 rounding slip) has been fixed — see `findings.md` for the complete list.

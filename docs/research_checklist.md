# Research Checklist

Status: **all steps complete.** This file tracks *what's done*; see `findings.md` for *what was found and why it mattered*.

## Step 1: Revenue data

- [x] AWS — Amazon.com quarterly earnings releases
- [x] Microsoft Azure — reported via the "Intelligent Cloud" segment proxy
- [x] Google Cloud — Alphabet quarterly earnings releases
- [x] Oracle Cloud — Oracle quarterly earnings releases
- [x] IBM Cloud — IBM quarterly earnings releases (see `findings.md` #6 — sourcing caveat)

## Step 2: Cross-check against a market-research snapshot

- [x] Cross-checked against Synergy Research's public commentary (cited in `Vendor_Dimension` and `Summary`)

## Step 3: Vendor dimension data

- [x] Parent company, founding year, HQ confirmed for all 5 vendors
- [x] Notable recent acquisitions researched and entered into `Vendor_Dimension`

## Step 4: Data quality check

- [x] `Analysis` tab's Data Completeness Check confirmed: 40/40 rows populated

## Step 5: Write real insights

- [x] Market share winners/losers — see `Summary` tab (corrected once, see `findings.md` #2)
- [x] Fastest/slowest growth — Google Cloud fastest, IBM slowest
- [ ] Acquisition-to-revenue correlation — deliberately not pursued (no clean signal in the data; see `findings.md` if this angle is revisited)
- [x] Data-quality caveats flagged
- [x] Forward-looking observation included

## Step 6: Final polish

- [x] All numeric/labeling errors found during review fixed — see `findings.md`
- [x] No cell contains literal "PLACEHOLDER" text (confirmed via full-workbook scan)
- [x] Both `Pivot_Chart` charts visually verified and a real bug fixed (see `findings.md` #3)
- [ ] Upload the finished workbook to GitHub or your portfolio site

## Step 7: Primary-source evidence (`../data/raw/`)

- [x] Real evidence document saved for all 40 vendor-quarter data points — see `../data/README.md`
- [x] Every figure checked against its real source — see `findings.md` #5, #6

## Step 8: Automated verification pipeline

- [x] `../scripts/verify_raw_data.py` built and passing with 0 mismatches across all 40 rows — see `../README.md` → "Updating this project" for how to run it

## Step 9: Project restructuring

- [x] Supporting docs moved into `docs/` (this file included), root kept to just `README.md` and the deliverable
- [x] `data/raw/` vendor folders and filenames standardized to lowercase `snake_case`, consistent between folder name and file prefix (previously mismatched, e.g. folder `Microsoft_Azure` vs file prefix `MSFT`)
- [x] All cross-references between docs updated to the new paths; pipeline re-run and re-verified (0 mismatches) after the move

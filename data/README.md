# Data Folder

This folder holds the actual primary-source evidence backing every number in `vendor_market_analysis.xlsx`'s `Raw_Data` and `Sources` tabs. Everything under `raw/` is a real, unmodified document fetched directly from the company/SEC source — not a summary or a citation-only reference.

## Structure

`raw/<vendor_slug>/` — one subfolder per vendor, one file per fiscal quarter's earnings release (Q1 2024 - Q4 2025, 8 quarters each). Filenames follow `s<sourceid>_<vendor_slug>_q<n>_<year>_<doctype>.<ext>` (all lowercase, underscore-separated), matching the Source ID (S1-S5, case-insensitive) used in the workbook's `Sources` tab.

| Vendor | Folder | Source ID | Coverage |
|---|---|---|---|
| AWS | `raw/aws/` | S1 | 8/8 quarters. Q1 2024-Q3 2025 are 8-K Exhibit 99.1 earnings-release PDFs from Amazon's IR site. Q4 2025 is the earnings-call slide deck (the exact earnings-release PDF filename pattern for that quarter couldn't be located, so the slides stand in). |
| Microsoft Azure (Intelligent Cloud proxy) | `raw/microsoft_azure/` | S2 | 8/8 quarters, real earnings press-release pages saved as `.html`. |
| Google Cloud | `raw/google_cloud/` | S3 | 8/8 quarters. Q1 2024 is the actual SEC EDGAR exhibit (`.htm`, fetched directly from `sec.gov/Archives`); the rest are 8-K Exhibit 99.1 PDFs from Alphabet's IR site. |
| Oracle Cloud | `raw/oracle_cloud/` | S4 | 8/8 quarters, real earnings press-release pages saved as `.html`. All 8 quarters turned out to be directly reported once checked — see note below. |
| IBM Cloud | `raw/ibm_cloud/` | S5 | 8/8 quarters covered (10 files - two quarters have both the press release and an investor supplemental exhibit saved). See note below: IBM never discloses a Red Hat-specific dollar figure in any of these documents. |

## Verification status

All 40 vendor-quarter data points have been checked against the files in this folder using `../scripts/verify_raw_data.py`. Current result: **0 mismatches** — every AWS, Microsoft, Google Cloud, and Oracle figure matches its real source exactly; IBM's 8 quarters correctly report "no dollar figure disclosed" (see below).

**Two things worth knowing before trusting a number here blindly** — full explanation in `../docs/findings.md`:
- **Oracle**: 3 quarters were originally mislabeled as estimated and 1 number was wrong by $100M. Both fixed (`../docs/findings.md` #5).
- **IBM**: none of these documents disclose a Red Hat-specific dollar figure anywhere — only growth percentages. IBM's dollar figures in the workbook are unverified estimates, not directly reported numbers (`../docs/findings.md` #6).

Run `python ../scripts/verify_raw_data.py` any time a new document is added here, or to re-check the existing ones. It only reports — it never writes to the workbook, so corrections are always a deliberate, reviewed step. See the "Updating this project" section in `../README.md` for the full workflow.

See the workbook's `Sources` tab for the full citation list.

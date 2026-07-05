# Findings Log — Data Quality & Fixes

This is the record of every real problem found in this project and how it was resolved. `research_checklist.md` tells you what's done; this file tells you *why* — read it before trusting a number you're unsure about, or before quoting this project in an interview.

Ordered by when each was found.

---

## 1. Docs said "template," workbook said "done"

**Found:** `README.md`, `PROJECT_BRIEF.md`, and `RESEARCH_CHECKLIST.md` were all written on 2026-07-04 describing the workbook as an empty template with placeholder revenue. But the `.xlsx` itself was last modified a day later (2026-07-05) and was actually fully populated — real revenue, real Sources tab, real Summary insights. Two different work sessions, and the docs from the first one never got updated after the second.

**Fixed:** Rewrote all three docs to match the workbook's actual state.

## 2. `Summary!A5` — wrong market-share claim

**Found:** The Summary tab's insight about AWS said its market share "eroded from roughly 40% to 36%." The `Analysis` tab's own computed Market Share % column told a different story: AWS was at 36.8% in Q1 2024 and 37.0% in Q4 2025 — essentially flat, peaking at 39.1% in Q3 2024. It never came near 40%, and it didn't erode.

**Fixed:** Rewrote the insight to describe the real pattern — AWS held its share roughly flat while growing in dollar terms, even as faster-growing but smaller rivals gained percentage points.

## 3. Both `Pivot_Chart` charts had a phantom series

**Found:** Exporting the charts to check them visually, the line chart failed to render at all (0-byte export) and the bar chart showed an extra "Vendor" legend entry with no visible bars. Inspecting the chart's series formulas showed both charts had an extra series plotting the table's *header row* as if it were data, not just as labels.

**Fixed:** Deleted the stray series from both charts. Each now shows exactly the 5 vendors and exports cleanly.

## 4. No real evidence existed — `data/` was empty

**Found:** The `Sources` tab cited where each number supposedly came from (SEC EDGAR URLs, publisher names), but no actual filing was ever saved anywhere in the project. `data/` held only a `.gitkeep` placeholder.

**Fixed:** Fetched and saved the real primary-source document (SEC filing or company earnings release) for every vendor/quarter into `../data/raw/<vendor_slug>/` — 40/40 data points now have a real, saved, citable document. See `../data/README.md` for the full mapping.

One detour worth recording: the first attempt at this (via background research agents) produced files that *looked* like evidence but were actually AI-written summaries of what the agent claimed to have found, not the real documents. This was caught by opening the files and noticing they read like notes ("Extracted figures: ...") rather than a press release. Root cause: the `WebFetch` tool always summarizes content through a model — it cannot return raw text. Re-fetched everything with direct HTTP requests instead, which return the actual page content.

## 5. Oracle Cloud — 3 quarters mislabeled, 1 number wrong

**Found:** Checking the real earnings releases against the workbook, all 8 of Oracle's quarters turned out to be directly disclosed — the 3 quarters the workbook marked "ESTIMATED — geometrically interpolated" didn't need to be. Two of those three dollar values were already correct by coincidence; the third (Q1 2025) was off by $100M (workbook had 6300, the real release says 6200).

**Fixed:** Relabeled all 3 quarters as directly reported, corrected Q1 2025 to 6200, and rewrote the Sources tab's Oracle methodology note. Oracle now has zero estimated quarters — every figure is a direct citation.

## 6. IBM Cloud — the whole revenue series has no traceable source

**Found:** The Sources tab claimed IBM's Hybrid Cloud (Red Hat) dollar figures came from a "segment-recast exhibit." Checking IBM's actual 8-K earnings releases and investor supplemental decks for all 8 quarters (Q1 2024–Q4 2025), **Red Hat/Hybrid Cloud is never disclosed as a dollar figure anywhere — only as a YoY growth percentage** (e.g. "Red Hat up 9%", later "Hybrid Cloud (Red Hat) up 10%"). The only real dollar figures IBM discloses are broader ones (Software segment total, or "Hybrid Platform & Solutions," which bundles Red Hat with three other product lines).

**Not fixed, deliberately — relabeled instead.** There's no way to know where the original $1,510M–$1,960M figures came from, and replacing them with a different, broader metric (e.g. Hybrid Platform & Solutions) would change IBM's numbers by roughly 3x and ripple into every vendor's market share. That's a bigger decision than a data-quality fix. Instead, every mention of IBM's sourcing (`Sources`, `Raw_Data` notes, `Vendor_Dimension`, `Summary`) has been rewritten to say plainly: **these dollar figures are unverified estimates, not directly reported numbers.** This is the one part of the workbook that still needs a real answer if you want to present it with full confidence — see "Open questions" below.

## 7. Built a repeatable verification pipeline instead of one-off manual checks

**Built:** `../scripts/verify_raw_data.py` — reads every file in `../data/raw/`, extracts that quarter's reported figure using a documented, source-confirmed rule per vendor, and compares it to `Raw_Data`. Read-only; it reports, it never writes.

**Immediate payoff:** running it precisely (to the dollar, not just a spot-check) surfaced one more real discrepancy that had been missed by every manual check up to that point.

## 8. Google Cloud Q1 2024 — off by $4M

**Found:** the pipeline flagged `Raw_Data` at 9570 against the real filing's 9,574 — every other quarter in the workbook rounds to the nearest $100M, but this one cell used the nearest $10M instead. A trivial, inconsistent-rounding artifact, not a research error.

**Fixed:** corrected to 9574. Re-ran the pipeline: **0 mismatches across all 40 rows.**

---

## Open questions (not resolved, worth knowing about)

- **IBM's real dollar figures are still unknown.** If asked in an interview, be upfront: the growth percentages IBM discloses are real and verified; the dollar base they're applied to is not traceable to anything IBM has published. See Finding 6.
- **AWS Q4 2025** evidence is an earnings-call slide deck, not the actual earnings-release document — the exact release URL for that quarter couldn't be located. The revenue figure itself (35,600) still matches what's visible in the slides, but it's a weaker source than the other 7 quarters.
- **Google Cloud Q1 2024**'s evidence file is the raw SEC EDGAR exhibit; every other Google Cloud quarter is the company's own IR-site PDF. Different source, same publisher, no issue — just noting it's not perfectly uniform.

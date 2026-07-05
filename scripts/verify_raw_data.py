"""
Verification pipeline for vendor_market_analysis.xlsx.

Reads every primary-source document in data/raw/<Vendor>/, extracts that
quarter's reported cloud revenue using a documented per-vendor rule, and
compares it against what's currently entered in the Raw_Data tab.

This is READ-ONLY. It never writes to the workbook. It prints (and saves)
a comparison report; a human decides whether to apply any correction.

Usage:
    python scripts/verify_raw_data.py

To add a new quarter later:
    1. Save the new earnings-release document into data/raw/<vendor_slug>/,
       following the existing naming convention (all lowercase, underscore-separated):
       s<id>_<vendor_slug>_q<n>_<year>_<doctype>.<ext>
       e.g. s1_aws_q1_2026_8k_ex99-1_earnings_release.pdf
    2. Add the new (Vendor, Quarter) row to Raw_Data in the workbook as usual.
    3. Re-run this script. It will pick up the new file automatically and
       report whether the extracted figure matches what you entered.
"""
import glob
import html
import os
import re

import openpyxl

try:
    import pdfplumber
except ImportError:
    pdfplumber = None

PROJECT_ROOT = r"D:\Vendor_Market_Analysis_Project"
DATA_RAW = os.path.join(PROJECT_ROOT, "data", "raw")
WORKBOOK = os.path.join(PROJECT_ROOT, "vendor_market_analysis.xlsx")

# Which evidence file to prefer per vendor when a quarter has more than one
# saved document (e.g. IBM sometimes has both Ex99.1 and Ex99.2 for one
# quarter). Files matching a listed keyword are skipped as secondary/duplicate.
# Matched case-insensitively against the filename.
SKIP_KEYWORDS = ["supplemental", "earnings_call_remarks", "earnings_call_slides"]

QUARTER_RE = re.compile(r"q([1-4])_(\d{4})", re.IGNORECASE)


def get_text(filepath):
    """Return plain text content of a .pdf, .html, or .htm file."""
    ext = os.path.splitext(filepath)[1].lower()
    if ext == ".pdf":
        if pdfplumber is None:
            return None
        with pdfplumber.open(filepath) as pdf:
            return "\n".join(page.extract_text() or "" for page in pdf.pages)
    elif ext in (".html", ".htm"):
        with open(filepath, encoding="utf-8", errors="ignore") as f:
            raw = f.read()
        text = re.sub(r"<[^>]+>", " ", raw)
        text = html.unescape(text)  # decode &#160; (nbsp), &#8226; (bullet), etc.
        text = re.sub(r"\s+", " ", text)
        return text
    return None


def to_millions(dollar_str, unit="billion"):
    """Convert a '$X.X' figure to $M given its stated unit."""
    val = float(dollar_str.replace(",", ""))
    return round(val * 1000) if unit == "billion" else round(val)


# --- Per-vendor extraction rules -------------------------------------------
# Each function takes full document text and returns (value_in_millions, evidence_snippet)
# or (None, reason_string) if it can't find a confident figure.

def extract_aws(text):
    # Segment table: "AWS\nNet sales $ 21,354 $ 25,037" (prior-year, current-year)
    m = re.search(r"AWS\s*Net sales\s*\$?\s*([\d,]+)\s*\$?\s*([\d,]+)", text)
    if not m:
        return None, "Could not find 'AWS ... Net sales' segment table row"
    current = int(m.group(2).replace(",", ""))
    rounded = round(current / 100) * 100
    return (current, rounded), f"Segment table: AWS Net sales ${m.group(1)} -> ${m.group(2)} (exact)"


def extract_google_cloud(text):
    # Revenue table only (not the Operating income table, which also has a
    # "Google Cloud" line with much smaller numbers). Restrict search to the
    # text before the first "Total revenues", which only appears in the
    # revenue table.
    cutoff = text.find("Total revenues")
    if cutoff == -1:
        return None, "Could not find 'Total revenues' anchor to isolate the revenue table"
    revenue_section = text[:cutoff]
    matches = list(re.finditer(r"Google Cloud\s+([\d,]+)\s+([\d,]+)", revenue_section))
    if not matches:
        return None, "Could not find 'Google Cloud' revenue row before 'Total revenues'"
    m = matches[-1]  # closest one to the Total revenues anchor
    current = int(m.group(2).replace(",", ""))
    rounded = round(current / 100) * 100
    return (current, rounded), f"Revenue table: Google Cloud {m.group(1)} -> {m.group(2)} (exact)"


def extract_microsoft_azure(text):
    # Prose: "Revenue in Intelligent Cloud was $26.7 billion and increased 21%"
    m = re.search(r"Revenue in Intelligent Cloud was \$([\d.]+)\s*billion", text)
    if not m:
        return None, "Could not find 'Revenue in Intelligent Cloud was $X billion' sentence"
    val = to_millions(m.group(1))
    return (val, val), f"Prose: 'Revenue in Intelligent Cloud was ${m.group(1)} billion'"


def extract_oracle(text):
    # Prose: "Q3 Cloud Revenue (IaaS plus SaaS) $6.2 billion, up 23%..."
    m = re.search(r"Cloud Revenue \(IaaS plus SaaS\)\s*\$\s*([\d.]+)\s*billion", text)
    if not m:
        return None, "Could not find 'Cloud Revenue (IaaS plus SaaS) $X billion' sentence"
    val = to_millions(m.group(1))
    return (val, val), f"Prose: 'Cloud Revenue (IaaS plus SaaS) ${m.group(1)} billion'"


def extract_ibm(text):
    # IBM never discloses a Red Hat/Hybrid Cloud dollar figure - only growth %.
    # Report the growth % as informational evidence, but always return None
    # for the dollar value since one doesn't exist to check.
    m = re.search(r"(?:Hybrid Platform (?:&|and) Solutions|Hybrid Cloud \(Red Hat\))[^.]*?(?:Red Hat\s+)?(?:up|down)\s*(\d+)\s*percent", text)
    growth = f", disclosed growth: {m.group(1)}%" if m else ""
    return None, f"No dollar figure disclosed for Red Hat/Hybrid Cloud in this filing (by design - IBM only reports growth %){growth}"


EXTRACTORS = {
    "aws": extract_aws,
    "google_cloud": extract_google_cloud,
    "microsoft_azure": extract_microsoft_azure,
    "oracle_cloud": extract_oracle,
    "ibm_cloud": extract_ibm,
}

VENDOR_LABELS = {
    "aws": "AWS",
    "google_cloud": "Google Cloud",
    "microsoft_azure": "Microsoft Azure",
    "oracle_cloud": "Oracle Cloud",
    "ibm_cloud": "IBM Cloud",
}


def load_raw_data_values():
    """Return {(vendor_label, 'Q1 2024'): revenue_value} from the workbook."""
    wb = openpyxl.load_workbook(WORKBOOK, data_only=True)
    rd = wb["Raw_Data"]
    values = {}
    for row in range(5, 45):
        vendor = rd.cell(row=row, column=1).value
        period = rd.cell(row=row, column=4).value
        revenue = rd.cell(row=row, column=5).value
        if vendor and period:
            values[(vendor, period)] = revenue
    return values


def pick_primary_file(files):
    """If multiple files exist for one quarter, prefer the main press release/exhibit."""
    preferred = [f for f in files if not any(k in f.lower() for k in SKIP_KEYWORDS)]
    return preferred[0] if preferred else files[0]


def main():
    raw_values = load_raw_data_values()
    results = []

    for folder, vendor_label in VENDOR_LABELS.items():
        folder_path = os.path.join(DATA_RAW, folder)
        if not os.path.isdir(folder_path):
            continue
        all_files = sorted(glob.glob(os.path.join(folder_path, "*")))

        # group files by quarter
        by_quarter = {}
        for f in all_files:
            m = QUARTER_RE.search(os.path.basename(f))
            if not m:
                continue
            q_label = f"Q{m.group(1)} {m.group(2)}"
            by_quarter.setdefault(q_label, []).append(f)

        for q_label in sorted(by_quarter, key=lambda s: (s.split()[1], s.split()[0])):
            filepath = pick_primary_file(by_quarter[q_label])
            fname = os.path.basename(filepath)
            text = get_text(filepath)
            if text is None:
                results.append((vendor_label, q_label, fname, None, None, "SKIPPED (no text extractor for this file type)"))
                continue

            extraction, evidence = EXTRACTORS[folder](text)
            current = raw_values.get((vendor_label, q_label))
            extracted_display = extraction[0] if extraction else None

            if extraction is None:
                status = "NO FIGURE DISCLOSED" if "No dollar figure" in evidence else "EXTRACTION FAILED"
            elif current is None:
                status = "NO CURRENT VALUE IN SHEET"
            elif current in extraction:  # matches either the exact or rounded-to-100M figure
                status = "MATCH"
            else:
                status = f"MISMATCH (sheet={current}, evidence={extraction[0]} exact / {extraction[1]} rounded)"

            results.append((vendor_label, q_label, fname, extracted_display, current, status, evidence))

    # --- Report -------------------------------------------------------------
    print(f"{'Vendor':<18} {'Quarter':<10} {'Sheet':>8} {'Evidence':>10}  Status")
    print("-" * 100)
    mismatches = []
    for r in results:
        vendor, q, fname, extracted, current, status = r[0], r[1], r[2], r[3], r[4], r[5]
        print(f"{vendor:<18} {q:<10} {str(current):>8} {str(extracted):>10}  {status}")
        if status.startswith("MISMATCH"):
            mismatches.append(r)

    print()
    print(f"Total rows checked: {len(results)}")
    print(f"Mismatches requiring attention: {len(mismatches)}")
    for m in mismatches:
        print(f"  - {m[0]} {m[1]}: {m[6]}")

    return results


if __name__ == "__main__":
    main()

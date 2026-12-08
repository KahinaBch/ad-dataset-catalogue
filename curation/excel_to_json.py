"""Copy the Verified rows of the curation workbook into data/neuroimaging_genetics.json.

Usage (from the repository root, with a Python that has openpyxl):
    python curation/excel_to_json.py            # updates the JSON in place
    python curation/excel_to_json.py --dry-run  # only reports what would change

Rows whose "Review status" is Verified or "To be further verified" are written,
with that status as `curation_status` (new ids are appended, existing ids
replaced); other rows are ignored. An entry keeps its curated_on date unless
one of its values changed. Values are normalised to schema.md: lowercase ids,
DOIs without the https://doi.org/ prefix, list fields split on commas, notes in
brackets dropped from countries, data_types typos fixed, `access` derived from
Access (curated).
"""
import json, re, sys
from datetime import date
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parent.parent
XLSX = ROOT / "curation/neuroimaging_genetics_curation.xlsx"
JSON = ROOT / "data/neuroimaging_genetics.json"
CURATED_BY = "Kahina Baouche"
TODAY = date.today().isoformat()
DRY_RUN = "--dry-run" in sys.argv
PUBLISHED_STATUSES = ["Verified", "To be further verified"]

VOCAB = ["MRI", "PET", "CSF", "Blood", "Genetics", "Proteomics", "Metabolomics", "Transcriptomics",
         "Epigenomics", "Exposomics", "Cognitive", "Clinical", "Neuropathology", "Lifestyle", "EEG",
         "MEG", "Eye-tracking", "Sleep"]
TYPE_FIX = {"Clinincal": "Clinical", "Metabolomic": "Metabolomics", "APOE status": "Genetics", "fMRI": "MRI"}
ORIGIN_FIX = {"USA (and Canada)": ["USA", "Canada"], "Canada (Great Montreal)": ["Canada"]}
ACCESS_MAP = {"Open": "open", "Application-based (Easy)": "partial", "Application-based (Extensive)": "restricted"}
notes = []


def s(v):
    if v is None:
        return None
    v = str(v).replace("\xa0", " ").strip()
    return v or None


def split(v):
    return [p.strip() for p in str(v).split(",") if p.strip()] if s(v) else []


def dedupe(xs):
    out = []
    for x in xs:
        if x not in out:
            out.append(x)
    return out


def to_int(v):
    if isinstance(v, (int, float)):
        return int(v)
    m = re.search(r"\d[\d,]*", str(v or ""))
    return int(m.group().replace(",", "")) if m else None


def to_float(v):
    if isinstance(v, (int, float)):
        return float(v)
    m = re.match(r"\s*(\d+(\.\d+)?)", str(v or ""))
    return float(m.group(1)) if m else None


def link(v, rid, field):
    v = s(v)
    if v is None:
        return None
    if v.startswith("10."):
        return "https://doi.org/" + v
    if v.startswith("http"):
        return v
    notes.append(f"{rid}: {field} '{v}' is not a link -> null")
    return None


def build(get, cell, rid, status):
    types = []
    for t in split(get("data_types")):
        if t in TYPE_FIX:
            notes.append(f"{rid}: data_types '{t}' -> '{TYPE_FIX[t]}'")
            t = TYPE_FIX[t]
        if t not in VOCAB:
            notes.append(f"{rid}: data_types '{t}' not in vocabulary (kept)")
        types.append(t)

    origin_raw = s(get("origin"))
    origin = ORIGIN_FIX.get(origin_raw) or split(re.sub(r"\s*\([^)]*\)", "", origin_raw or ""))
    if origin_raw and "(" in origin_raw:
        notes.append(f"{rid}: origin '{origin_raw}' -> {origin}")

    curated = s(get("Access (curated)"))
    orig = s(get("access (original)"))
    access = ACCESS_MAP.get(curated) or orig

    n_raw = get("n_subjects")
    n = to_int(n_raw)
    if not isinstance(n_raw, (int, float)):
        notes.append(f"{rid}: n_subjects '{n_raw}' -> {n}")
    n_note = get("n_note")
    n_note = f"{n_note:,}" if isinstance(n_note, (int, float)) else (s(n_note) or "")

    pw = get("%_Women")
    if isinstance(pw, (int, float)):
        if "%" in cell("%_Women").number_format:
            pw = round(pw * 100, 1)
    else:
        pw = to_float(pw) if s(pw) and s(pw).lower() != "unknown" else None

    year = to_int(get("year"))
    if year is None:
        notes.append(f"{rid}: year is empty (schema requires one)")
    doi = re.sub(r"^https?://(dx\.)?doi\.org/", "", s(get("doi")) or "")
    if not doi:
        notes.append(f"{rid}: doi is empty")

    return {
        "id": rid, "name": s(get("name")), "full_name": s(get("full_name")),
        "year": year, "data_types": dedupe(types), "access": access,
        "n_subjects": n, "n_note": n_note, "origin": origin, "doi": doi,
        "url": s(get("url")), "notes": s(get("notes")) or "",
        "access_level": curated,
        "data_request_link": link(get("Data request link"), rid, "data_request_link"),
        "datasheet_link": link(get("Datasheet link"), rid, "datasheet_link"),
        "access_requirements": s(get("Access requirements / notes")),
        "design": s(get("design")) or "unknown",
        "data_level": dedupe(split(get("data_level"))) or ["unknown"],
        "life_stage": dedupe(split(get("life_stage"))) or ["unknown"],
        "age_range_at_entry": s(get("Range_at_entry")),
        "mean_age_baseline": to_float(get("mean_age_baseline/")),
        "access_difficulty": s(get("access_difficulty")) or "unknown",
        "ethnic_diversity": s(get("ethnic_diversity")) or "unknown",
        "ethnic_diversity_note": s(get("ethnic_diversity_note")),
        "percent_women": pw,
        "percent_women_source": s(get("%_Women source")),
        "womens_health": s(get("womens_health")) or "unknown",
        "curation_status": status, "curated_on": TODAY, "curated_by": CURATED_BY,
    }


def main():
    ws = openpyxl.load_workbook(XLSX)["Catalogue"]
    header = [c.value for c in ws[1]]
    col = {h: i for i, h in enumerate(header)}
    data = json.loads(JSON.read_text(encoding="utf-8"))
    index = {d["id"]: i for i, d in enumerate(data)}
    changed, added = [], []

    for cells in ws.iter_rows(min_row=2):
        get = lambda h: cells[col[h]].value
        cell = lambda h: cells[col[h]]
        status = s(get("Review status"))
        if status not in PUBLISHED_STATUSES or not s(get("id")):
            continue
        rid = s(get("id")).lower()
        entry = build(get, cell, rid, status)
        if rid in index:
            old = data[index[rid]]
            strip = lambda d: {k: v for k, v in d.items() if k != "curated_on"}
            if strip(old) == strip(entry):
                entry["curated_on"] = old.get("curated_on", TODAY)
            else:
                changed.append(rid)
            data[index[rid]] = entry
        else:
            index[rid] = len(data)
            data.append(entry)
            added.append(rid)

    print(f"{'Would add' if DRY_RUN else 'Added'} {len(added)}: {added}")
    print(f"{'Would change' if DRY_RUN else 'Changed'} {len(changed)}: {changed}")
    print(f"Total entries: {len(data)}")
    for n in notes:
        print("  note:", n)
    if not DRY_RUN:
        JSON.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()

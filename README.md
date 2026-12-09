# AD Dataset Catalogue

**Sub-repository 1 of 4** — GBM6330E Final Project | KahinaBch  
🌐 [Main Website](https://kahinabch.github.io/ad-diversity-website) 

---

## Purpose

A community-maintained, open-access catalogue of all publicly documented datasets available for **Alzheimer's disease research**. Covers neuroimaging, genetics, proteomics, exposomics, transcriptomics, and clinical data.

Each entry also records how to get access (curated access level, request link, requirements), study design, data level, life stage, ethnic diversity, the percentage of women and the women's health data collected.

## Structure

```
data/
  neuroimaging_genetics.json            ← Published dataset catalogue (JSON), read by the website
curation/
  neuroimaging_genetics_curation.xlsx   ← Curation workbook: the source of the JSON
  excel_to_json.py                      ← Writes the published rows of the workbook to the JSON
docs/
  contributing.md                       ← How to add a dataset via Pull Request
schema.md                               ← Field definitions, curation status and validation rules
```

## Current Coverage

72 datasets: 51 verified (✓) and 21 to be further verified (◐). As of 9 December 2026.

| Region | Count |
|--------|-------|
| North America | 27 |
| Europe | 23 |
| Asia-Pacific | 16 |
| Latin America | 8 |
| Africa | 3 |
| Middle East / South Asia | 3 |

A dataset that recruits in several regions is counted in each of them, so the region counts add up to more than 72.

## Updating the Catalogue

1. Edit `curation/neuroimaging_genetics_curation.xlsx` and set each row's **Review status**. Only rows marked **Verified** or **To be further verified** are published.
2. Run the sync from the repository root (needs Python with `openpyxl`):
   ```bash
   python curation/excel_to_json.py --dry-run   # show what would change
   python curation/excel_to_json.py             # update data/neuroimaging_genetics.json
   ```
3. Commit and push the workbook and the JSON to `main`. When the JSON changes, the *Redeploy website* workflow asks the [website](https://kahinabch.github.io/ad-diversity-website) to rebuild, and the new catalogue is live a few minutes later.

## Contributing

See [docs/contributing.md](docs/contributing.md) for instructions on adding a missing dataset via Pull Request.

## Schema

See [schema.md](schema.md) for the full data schema and controlled vocabulary.

## License

CC BY 4.0 — Open for academic use and community extension.

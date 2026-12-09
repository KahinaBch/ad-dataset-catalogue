# Dataset Catalogue Schema

This document defines the schema for all dataset entries in this catalogue.

## File: `data/neuroimaging_genetics.json`

The file is a JSON array with one object per dataset. It is generated from the curation workbook
(`curation/neuroimaging_genetics_curation.xlsx`) by `curation/excel_to_json.py`: edit the workbook,
then run the script, rather than editing the JSON by hand.

### Core fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `id` | string | ✅ | Unique lowercase identifier (e.g., `"adni"`) |
| `name` | string | ✅ | Short dataset name (e.g., `"ADNI"`) |
| `full_name` | string | ✅ | Full official name of the dataset |
| `year` | integer | ✅ | Year of first publication or establishment |
| `data_types` | string[] | ✅ | List from controlled vocabulary (see below) |
| `access` | enum | ✅ | One of: `"open"`, `"partial"`, `"restricted"`. Derived from `access_level` (see Access Levels) |
| `n_subjects` | integer | ✅ | Approximate number of participants (used for sorting) |
| `n_note` | string | ✅ | Human-readable participant count and breakdown (e.g., `"2,359 (1,112 inception + 1,247 enrichment)"`) |
| `origin` | string[] | ✅ | Country/countries of participant recruitment |
| `doi` | string | ✅ | DOI of the primary publication (without `https://doi.org/`); `""` only if no primary publication was found |
| `url` | string | ✅ | Official dataset/resource URL |
| `notes` | string | ✅ | Brief scientific notes, limitations, overlaps with other cohorts |

### Access fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `access_level` | enum | ✅ | Curated access level: `"Open"`, `"Application-based (Easy)"` or `"Application-based (Extensive)"` |
| `data_request_link` | string \| null | | URL of the data request / application page |
| `datasheet_link` | string \| null | | URL of the data dictionary, variable list or data-availability document |
| `access_requirements` | string \| null | | How access works: application steps, agreements, fees, typical turnaround |
| `access_difficulty` | enum | ✅ | `"easy"`, `"moderate"`, `"hard"` or `"unknown"` |

### Study design and population fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `design` | enum | ✅ | `"longitudinal"`, `"cross-sectional"`, `"both"` or `"unknown"` |
| `data_level` | string[] | ✅ | Any of `"raw"`, `"preprocessed"`, `"processed"`; `["unknown"]` if not known |
| `life_stage` | string[] | ✅ | Any of `"childhood"`, `"early adulthood"`, `"midlife"`, `"late life"`; `["unknown"]` if not known |
| `age_range_at_entry` | string \| null | | Age range at enrolment, as reported (e.g., `"55–90"`, `"≥65"`) |
| `mean_age_baseline` | number \| null | | Mean age at baseline, in years |
| `ethnic_diversity` | enum | ✅ | `"High"`, `"Medium"`, `"Low"` or `"unknown"` |
| `ethnic_diversity_note` | string \| null | | Composition figures or description behind the diversity level |
| `percent_women` | number \| null | | Percentage of female participants (0–100) |
| `percent_women_source` | string \| null | | Sample the percentage describes and its source (URL) |
| `womens_health` | string | ✅ | Women's health data collected (menopause, hormone therapy, reproductive history…), `"none"` or `"unknown"` |

### Curation fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `curation_status` | enum | ✅ | `"Verified"` or `"To be further verified"` (see Curation Status) |
| `curated_on` | string | ✅ | Date the entry was last curated or changed (`YYYY-MM-DD`) |
| `curated_by` | string | ✅ | Name of the curator (e.g., `"Kahina Baouche"`) |

## Controlled Vocabulary — `data_types`

Only use values from this list:
```
MRI, PET, CSF, Blood, Genetics, Proteomics, Metabolomics,
Transcriptomics, Epigenomics, Exposomics, Cognitive, Clinical,
Neuropathology, Lifestyle, EEG, MEG, Eye-tracking, Sleep
```

## Access Levels

`access_level` is the curated value; `access` is kept for compatibility and follows it:

| `access_level` | `access` | Meaning |
|----------------|----------|---------|
| `"Open"` | `"open"` | Freely downloadable, no application (at most a simple registration or click-through licence) |
| `"Application-based (Easy)"` | `"partial"` | Application or data use agreement needed, but routinely granted to qualified researchers; standard online form, short turnaround |
| `"Application-based (Extensive)"` | `"restricted"` | Needs institutional agreement, ethics approval, project proposal review, collaboration with the study team, fees, or long/uncertain approval |

## Curation Status

Only workbook rows with one of these review statuses are written to the JSON:

| Value | Meaning | Website |
|-------|---------|---------|
| `"Verified"` | All fields checked against the cited sources | ✓ |
| `"To be further verified"` | Added from catalogues and profile papers; not yet fully checked | ◐ |

Rows marked "To review", "Needs correction" or "Flagged" in the workbook are not published.

## Validation Rules

- `id` must be unique and lowercase
- `year` must be ≥ 1950 and ≤ current year
- `doi` must not include `https://doi.org/` prefix
- `access` must be exactly one of the three enum values, consistent with `access_level`
- `data_types` must only contain items from the controlled vocabulary above
- `origin` must use ISO country names (e.g., `"USA"`, `"UK"`, `"France"`), without notes in brackets
- `percent_women` is a percentage (0–100), not a fraction
- Links (`url`, `data_request_link`, `datasheet_link`) must start with `http`
- The website build rejects the file if an entry lacks `id`, `name`, `full_name`, `access`, `n_note` or `url`,
  if `year` or `n_subjects` is not a number, if `data_types` or `origin` is not a list, or if an `id` is repeated

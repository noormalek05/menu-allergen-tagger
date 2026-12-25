# Menu Allergen Tagger

[![Live Demo](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://menu-allergen-tagger.streamlit.app/)

**Live Demo:** https://menu-allergen-tagger.streamlit.app/

A small, explainable tagging service for the supplied 300-dish menu dataset.

## What it does
- Reads `data/menu.csv` (one dish per row).
- Assigns diet as `veg`, `egg`, or `non-veg`.
- Assigns `nuts`, `dairy`, and `gluten` as `yes`/`no` for dishes with a known menu profile.
- Sends uncertain dishes to a human-review queue. For these rows, the requested tag fields are blank and `needs_review=yes`.
- Produces `outputs/tags.csv` and `outputs/review_queue.csv`, plus a terminal summary.

## Live demo

Try the deployed Streamlit application: **[Menu Allergen Tagger](https://menu-allergen-tagger.streamlit.app/)**.

The dashboard lets you use the included sample or upload a compatible CSV, inspect automatically tagged dishes and the human-review queue, and download the generated CSV results.

## Source code

[View this project on GitHub](https://github.com/noormalek05/menu-allergen-tagger).

## Run locally
```bash
python -m pip install -r requirements.txt
python src/run.py
```

Optional interactive dashboard:
```bash
streamlit run app.py
```
Upload a compatible CSV or use the included sample. The dashboard displays the summary, result table, review queue, and CSV downloads.

## Run result on the supplied dataset

The included run processes all **300** source rows and produces:
- **238** automatically tagged rows
- **62** rows in the human-review queue
- Auto-tagged diet counts: **161 veg**, **16 egg**, **61 non-veg**

The counts are generated from the included `menu.csv` and can be reproduced with `python src/run.py`.

## Output contract
`tags.csv` has exactly these columns:
`id,diet,nuts,dairy,gluten,needs_review`

## Safety and design choices
This assessment explicitly says a missed allergen is worse than an unnecessary flag and uncertain dishes must go to a person. Therefore this implementation is intentionally conservative:
- It uses a curated, auditable profile for common dishes present in this dataset, including common Indian menu names and transliterations.
- Direct ingredient evidence can only increase an allergen flag; it does not silently clear a flag.
- Generic, seasonal, combo, chef-special, incomplete, and unrecognized dishes are routed to review rather than guessed.
- The profile is a first-pass menu-level estimate, not a verified ingredient declaration. Restaurant recipe variation, substitutions, shared fryers, and cross-contact are not inferable from this CSV. A production customer-facing allergy filter must require restaurant-confirmed ingredient/allergen data and cross-contact declarations before treating a `no` as safe.

## Design note: operating at 50,000 new dishes per week
- **Ingestion and validation:** land each weekly batch in object storage; validate schema, encoding, required IDs, duplicates, and restaurant metadata; quarantine malformed rows.
- **Normalize and enrich:** normalize spelling, transliterations, abbreviations, and common Hindi/regional dish names; retain original text and normalized text for audit. Add restaurant-specific ingredient dictionaries and verified recipe metadata.
- **Two-stage tagging:** use high-recall ingredient/dish rules first, then a calibrated multilingual model for candidate labels. Use per-label confidence and explicit abstention; any low-confidence or conflicting prediction goes to review.
- **Human-in-the-loop:** prioritize uncertain and high-severity allergen cases; capture reviewer decisions and evidence, and feed approved corrections into versioned rules/training data.
- **Trust and evaluation:** maintain a restaurant- and cuisine-stratified gold set; measure per-allergen recall (especially false negatives), precision, review rate, calibration, and drift. Set a strict recall target and block releases that regress.
- **Operations and auditability:** process in idempotent batches with queues, retries, monitoring, model/rule versioning, traceable evidence, and rollback. Sample auto-approved rows for audits and re-review when restaurant recipes change.

## Limitations
The supplied file contains dish names, descriptions, restaurant, and price only; it does not contain full ingredient lists, recipes, preparation details, or cross-contact information. Consequently, this prototype does not claim clinical/allergy-grade certainty. Human verification is essential before production use.

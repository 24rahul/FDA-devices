# FDA AI/ML Device Clinical Evidence

Three-step pipeline to map clinical evidence for FDA-cleared AI/ML medical devices.
Data source: [FDA AI/ML device list](https://www.fda.gov/medical-devices/software-medical-device-samd/artificial-intelligence-enabled-medical-devices) (1,248 devices as of July 2025).

- **s1** -- PubMed search for outcome studies (mortality, morbidity, LOS, readmissions, complications)
- **s2** -- scrape FDA 510(k) pages for ClinicalTrials.gov links
- **s3** -- pull published abstracts for trials found in s2

## quickstart

```
pip install -r requirements.txt
cp .env.example .env   # fill in NCBI_EMAIL at minimum
```

Run everything:
```
python run_all.py --input data/device_list.xlsx
```

Or run phases individually:
```
python s1_pubmed_search.py --input data/device_list.xlsx
python s2_fda_scrape.py --input data/device_list.xlsx
python s3_trial_results.py --input data/s2_fda_trial_links.csv
```

Use `--skip-s1`, `--skip-s2`, `--skip-s3` flags with `run_all.py` to skip phases.

## input

xlsx or csv with columns: `Device`, `Company`, `ID` (510(k) number).
Column names configurable via `--device-col`, `--company-col`, `--id-col`.

## output (all in `data/`)

- `s1_pubmed_results.csv` -- device, article_found, abstract
- `s2_fda_trial_links.csv` -- 510k ID, ctgov url
- `s3_trial_publications.csv` -- 510k ID, ctgov url, abstracts (semicolon-delimited)

## config

env vars (or `.env` file):
- `NCBI_EMAIL` (required) -- your email for NCBI E-utilities
- `NCBI_API_KEY` (optional) -- bumps rate limit from 3/s to 10/s
- `OUTPUT_DIR` -- defaults to `data/`

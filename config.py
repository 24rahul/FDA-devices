import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

NCBI_EMAIL   = os.getenv("NCBI_EMAIL", "")
NCBI_API_KEY = os.getenv("NCBI_API_KEY", "")
NCBI_TOOL    = "fda_device_scan"

# ~3 req/s without key, ~10 req/s with key per NCBI policy
NCBI_DELAY = 0.10 if NCBI_API_KEY else 0.35
FDA_DELAY  = 0.35

OUTPUT_DIR = Path(os.getenv("OUTPUT_DIR", "data"))
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

OUTCOME_TERMS = (
    'mortality OR morbidity OR "length of stay" '
    'OR readmission OR complication*'
)

ESEARCH  = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
ESUMMARY = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi"
EFETCH   = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"

FDA_PMN_BASE = "https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfPMN/pmn.cfm?ID="
FDA_HEADERS  = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/125 Safari/537.36"
}

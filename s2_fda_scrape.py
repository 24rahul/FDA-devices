#!/usr/bin/env python3
"""
Scrape FDA 510(k) summary pages for ClinicalTrials.gov links.
Tries direct <a> hrefs first, then falls back to regex for NCT ids in page text.
"""

import argparse, re, time
import requests
import pandas as pd
from bs4 import BeautifulSoup
from tqdm import tqdm

import config
from utils import get_logger

log = get_logger("s2")


def extract_ctgov_link(kid):
    try:
        r = requests.get(config.FDA_PMN_BASE + kid,
                         headers=config.FDA_HEADERS, timeout=20)
        soup = BeautifulSoup(r.text, "html.parser")

        # check for a direct clinicaltrials.gov anchor
        a = soup.find("a", href=re.compile(r"clinicaltrials\.gov", re.I))
        if a and a.get("href"):
            return a["href"].strip()

        # no link, but maybe an NCT id buried in the text
        m = re.search(r"(NCT\d{8})", soup.get_text())
        if m:
            return f"https://www.clinicaltrials.gov/study/{m.group(1)}"
    except Exception as e:
        log.warning("failed on %s: %s", kid, e)

    return ""


def main(input_file, output_file, id_col="ID"):
    from utils import load_device_list
    df = load_device_list(input_file)
    ids = df[id_col].dropna().astype(str).tolist()
    log.info("%d 510(k) IDs loaded", len(ids))

    links = []
    for kid in tqdm(ids, desc="fda 510(k) scrape"):
        links.append(extract_ctgov_link(kid))
        time.sleep(config.FDA_DELAY)

    out = pd.DataFrame({"ID": ids, "ctgov_url": links})
    out.to_csv(output_file, index=False)
    n = sum(1 for u in links if u)
    log.info("wrote %s -- %d/%d with ctgov links", output_file, n, len(ids))
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input", required=True)
    ap.add_argument("--output", default=str(config.OUTPUT_DIR / "s2_fda_trial_links.csv"))
    ap.add_argument("--id-col", default="ID")
    args = ap.parse_args()
    main(args.input, args.output, args.id_col)

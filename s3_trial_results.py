#!/usr/bin/env python3
"""
Given ctgov URLs from s2, pull linked PubMed abstracts for each trial.
"""

import argparse, re, time
import xml.etree.ElementTree as ET
import pandas as pd
from tqdm import tqdm

import config
from utils import get_logger, ncbi_params, safe_get

log = get_logger("s3")

MAX_PMIDS_PER_TRIAL = 20


def nct_from_url(url):
    m = re.search(r"(NCT\d{8})", str(url))
    return m.group(1) if m else ""


def get_pmids(nct):
    if not nct:
        return []
    r = safe_get(config.ESEARCH,
                 ncbi_params(db="pubmed", term=f"{nct}[si]",
                             retmode="json", retmax=MAX_PMIDS_PER_TRIAL))
    return r.json()["esearchresult"]["idlist"]


def fetch_abstract(pmid):
    r = safe_get(config.EFETCH,
                 ncbi_params(db="pubmed", id=pmid, retmode="xml"))
    root = ET.fromstring(r.text)
    parts = [" ".join(el.itertext()) for el in root.findall(".//AbstractText")]
    return " ".join(parts).strip()


def main(input_file, output_file, id_col="ID", url_col="ctgov_url"):
    df = pd.read_csv(input_file)[[id_col, url_col]].dropna()
    log.info("%d records with ctgov urls", len(df))

    rows = []
    for _, row in tqdm(df.iterrows(), total=len(df), desc="fetching abstracts"):
        nct = nct_from_url(row[url_col])
        try:
            pmids = get_pmids(nct)
            texts = [fetch_abstract(p) for p in pmids]
            combined = " | ".join(f"PMID-{p}: {a}" for p, a in zip(pmids, texts))
        except Exception as e:
            log.warning("%s (%s): %s", row[id_col], nct, e)
            combined = f"ERROR: {e}"

        rows.append({"ID": row[id_col], "ctgov_url": row[url_col],
                      "abstract": combined})
        time.sleep(config.NCBI_DELAY)

    out = pd.DataFrame(rows)
    out.to_csv(output_file, index=False, sep=";")
    ok = sum(1 for r in rows if r["abstract"] and not r["abstract"].startswith("ERROR"))
    log.info("wrote %s -- %d/%d with abstracts", output_file, ok, len(rows))
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input", required=True, help="s2 output csv")
    ap.add_argument("--output", default=str(config.OUTPUT_DIR / "s3_trial_publications.csv"))
    ap.add_argument("--id-col", default="ID")
    ap.add_argument("--url-col", default="ctgov_url")
    args = ap.parse_args()
    main(args.input, args.output, args.id_col, args.url_col)

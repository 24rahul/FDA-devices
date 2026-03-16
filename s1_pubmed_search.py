#!/usr/bin/env python3
"""
Sweep PubMed for clinical outcome studies on each FDA AI/ML device.
Looks for mortality, morbidity, LOS, readmission, complications.
"""

import argparse, re, time, unicodedata, urllib.parse
import pandas as pd
from tqdm import tqdm

import config
from utils import get_logger, ncbi_params, safe_get

log = get_logger("s1")


def _variants(name):
    """Spelling variants: strip TM/R, try no-space and hyphenated."""
    clean = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    clean = re.sub(r"[®™©]", "", clean).strip()
    return {clean, clean.replace(" ", ""), clean.replace(" ", "-")}


def _or_tiab(terms):
    return " OR ".join(f'"{t}"[tiab]' for t in terms)


def build_query(device, company):
    q = f"({_or_tiab(_variants(device))})"
    if pd.notna(company) and str(company).strip():
        q += f" AND ({_or_tiab(_variants(str(company)))})[ad]"
    q += f" AND ({config.OUTCOME_TERMS}) AND humans[mh]"
    return urllib.parse.quote_plus(q)


def get_first_hit(pmid):
    if not pmid:
        return ""
    r = safe_get(config.ESUMMARY, ncbi_params(db="pubmed", id=pmid, retmode="json"))
    info = r.json()["result"][str(pmid)]
    return f"{info.get('sortfirstauthor', '')}: {info.get('title', '')}"


def search_device(device, company):
    r = safe_get(
        config.ESEARCH,
        ncbi_params(db="pubmed", term=build_query(device, company),
                    retmode="json", retmax=1))
    es = r.json()["esearchresult"]
    if int(es["count"]) == 0:
        return 0, ""
    pmid = es["idlist"][0] if es["idlist"] else ""
    return 1, get_first_hit(pmid)


def main(input_file, output_file, device_col="Device", company_col="Company"):
    from utils import load_device_list
    df = load_device_list(input_file)[[device_col, company_col]].dropna()
    log.info("%d devices loaded", len(df))

    hits, abstracts = [], []
    for dev, comp in tqdm(df.itertuples(index=False, name=None), total=len(df),
                          desc="pubmed scan"):
        try:
            found, info = search_device(dev, comp)
        except Exception as e:
            log.warning("%s: %s", dev, e)
            found, info = 0, f"ERROR: {e}"
        hits.append(found)
        abstracts.append(info)
        time.sleep(config.NCBI_DELAY)

    out = pd.DataFrame({"Device": df[device_col].values,
                         "article_found": hits, "abstract": abstracts})
    out.to_csv(output_file, index=False)
    log.info("wrote %s -- %d/%d with articles", output_file, sum(hits), len(out))
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input", required=True)
    ap.add_argument("--output", default=str(config.OUTPUT_DIR / "s1_pubmed_results.csv"))
    ap.add_argument("--device-col", default="Device")
    ap.add_argument("--company-col", default="Company")
    args = ap.parse_args()
    main(args.input, args.output, args.device_col, args.company_col)

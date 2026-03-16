#!/usr/bin/env python3
"""Run the full pipeline: s1 (pubmed) -> s2 (fda scrape) -> s3 (trial pubs)."""

import argparse
from pathlib import Path
import config
from utils import get_logger

log = get_logger("pipeline")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input", required=True,
                    help="device list (xlsx/csv) with Device, Company, ID cols")
    ap.add_argument("--output-dir", default=str(config.OUTPUT_DIR))
    ap.add_argument("--device-col", default="Device")
    ap.add_argument("--company-col", default="Company")
    ap.add_argument("--id-col", default="ID")
    ap.add_argument("--skip-s1", action="store_true")
    ap.add_argument("--skip-s2", action="store_true")
    ap.add_argument("--skip-s3", action="store_true")
    args = ap.parse_args()

    out = Path(args.output_dir)
    out.mkdir(parents=True, exist_ok=True)

    # s1: pubmed outcome search
    s1_out = out / "s1_pubmed_results.csv"
    if not args.skip_s1:
        log.info("-- s1: pubmed search --")
        from s1_pubmed_search import main as run_s1
        run_s1(args.input, str(s1_out), args.device_col, args.company_col)

    # s2: fda 510(k) scrape
    s2_out = out / "s2_fda_trial_links.csv"
    if not args.skip_s2:
        log.info("-- s2: fda scrape --")
        from s2_fda_scrape import main as run_s2
        run_s2(args.input, str(s2_out), args.id_col)

    # s3: grab published abstracts for trials found in s2
    s3_out = out / "s3_trial_publications.csv"
    if not args.skip_s3:
        if not s2_out.exists():
            log.error("s3 needs s2 output at %s -- run s2 first", s2_out)
            return
        log.info("-- s3: trial publications --")
        from s3_trial_results import main as run_s3
        run_s3(str(s2_out), str(s3_out))

    log.info("done. outputs in %s", out)


if __name__ == "__main__":
    main()

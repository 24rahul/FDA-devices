import time, logging
import requests
import config


def get_logger(name):
    log = logging.getLogger(name)
    if not log.handlers:
        h = logging.StreamHandler()
        h.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
        log.addHandler(h)
    log.setLevel(logging.INFO)
    return log


def ncbi_params(**kw):
    p = dict(tool=config.NCBI_TOOL, email=config.NCBI_EMAIL, **kw)
    if config.NCBI_API_KEY:
        p["api_key"] = config.NCBI_API_KEY
    return p


def safe_get(url, params, retries=4, timeout=15):
    """GET with exp backoff on 429/502."""
    pause = 1.0
    for i in range(retries):
        try:
            r = requests.get(url, params=params, timeout=timeout)
            if r.status_code not in (429, 502):
                r.raise_for_status()
                return r
            logging.getLogger(__name__).warning(
                "got %d, retry %d in %.0fs", r.status_code, i+1, pause)
        except requests.exceptions.Timeout:
            logging.getLogger(__name__).warning("timeout, retry %d", i+1)
        time.sleep(pause)
        pause *= 2
    r = requests.get(url, params=params, timeout=timeout)
    r.raise_for_status()
    return r


def load_device_list(path):
    import pandas as pd
    if path.endswith(".xlsx"):
        return pd.read_excel(path)
    elif path.endswith(".csv"):
        return pd.read_csv(path)
    raise ValueError(f"need .xlsx or .csv, got {path}")

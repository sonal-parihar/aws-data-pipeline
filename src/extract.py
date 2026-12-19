import os
import logging
import requests
import pandas as pd

URL = "https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2024-01.parquet"
RAW_PATH = "data/raw/yellow_tripdata_2024-01.parquet"
SAMPLE_PATH = "data/raw/trips_sample.parquet"

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger(__name__)


def download(url, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if os.path.exists(path):
        log.info("File already exists, skipping download: %s", path)
        return path
    log.info("Downloading %s", url)
    with requests.get(url, stream=True, timeout=60) as r:
        r.raise_for_status()
        with open(path, "wb") as f:
            for chunk in r.iter_content(chunk_size=1024 * 1024):
                f.write(chunk)
    log.info("Saved to %s", path)
    return path


def make_sample(path, out_path, n=200_000):
    df = pd.read_parquet(path)
    log.info("Rows in source file: %d", len(df))
    sample = df.sample(n=min(n, len(df)), random_state=42)
    sample.to_parquet(out_path, index=False)
    log.info("Saved %d sample rows to %s", len(sample), out_path)
    return sample


if __name__ == "__main__":
    download(URL, RAW_PATH)
    make_sample(RAW_PATH, SAMPLE_PATH)
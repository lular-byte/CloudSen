import io, os, time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import geopandas as gpd
import pandas as pd
import requests

meta = gpd.read_parquet("data/cloudsen_metadata.parquet")
meta = meta[(meta["label_type"] == "high") & (meta["real_proj_shape"] == 509)]
source = meta.set_index("tortilla:id", verify_integrity=False)
download_dir = Path(os.environ["CLOUDSEN_DATA_DIR"]).expanduser().resolve()

def fetch(row, tries=6):
    src = source.loc[row["tortilla:id"]]
    url = src["internal:subfile"].split(",")[-1].removeprefix("/vsicurl/")
    start, length = int(src["tortilla:offset"]), int(src["tortilla:length"])
    headers = {"Range": f"bytes={start}-{start + length - 1}"}
    for attempt in range(tries):
        try:
            r = requests.get(url, headers=headers, timeout=120)
            r.raise_for_status()
            if r.status_code != 206 or len(r.content) != length:
                raise IOError(f"incomplete response ({r.status_code})")
            return int(row["tortilla:offset"]), r.content
        except Exception as e:
            print(f"retry {attempt + 1}: {e}")
            time.sleep(min(2 ** attempt * 5, 120))
    return None

for split in ["train", "validation", "test"]:
    with open(download_dir / f"{split}.taco", "r+b") as f:
        header = f.read(26)
        f.seek(int.from_bytes(header[2:10], "little"))
        footer = pd.read_parquet(io.BytesIO(
            f.read(int.from_bytes(header[10:18], "little"))))

        missing = []
        for _, row in footer.iterrows():
            f.seek(int(row["tortilla:offset"]))
            data = f.read(int(row["tortilla:length"]))
            if data.count(0) == len(data):
                missing.append(row)
        print(split, "missing:", len(missing))

        failed = 0
        with ThreadPoolExecutor(max_workers=2) as pool:
            for job in as_completed([pool.submit(fetch, r) for r in missing]):
                result = job.result()
                if result is None:
                    failed += 1
                    continue
                f.seek(result[0])
                f.write(result[1])
        print(split, "still failed:", failed)
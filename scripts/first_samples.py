from datasets import load_dataset
import pandas as pd

ds = load_dataset(
    "isp-uv-es/CloudSEN12Plus",
    split="train",
    streaming=True
)

rows = []

for i, sample in enumerate(ds):

    rows.append(
        {
            key: str(value)
            for key, value in sample.items()
        }
    )

    if i >= 100:
        break

df = pd.DataFrame(rows)

df.to_csv("outputs/first_100_samples.csv", index=False)

print(df.head())
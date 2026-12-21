import tacoreader
import pandas as pd
import numpy as np
import rasterio
from pathlib import Path


# Load the three datasets
data_dir = Path(r"C:\Users\amelia.gonzalez\CloudSEN12\data")

datasets = {
    split: tacoreader.load(str(data_dir / f"{split}.taco"))
    for split in ["train", "validation", "test"]
}


selected_samples = pd.read_csv("data/selected_samples.csv", keep_default_na=False)


# Select the first image from your selected sample
image_id = selected_samples["tortilla:id"].iloc[0]


# Find the image in the three datasets
for split, ds in datasets.items():

    matches = ds.index[
        ds["tortilla:id"] == image_id
    ]

    if len(matches) > 0:
        dataset = ds
        idx = matches[0]
        print(f"Image found in {split}")
        break

else:
    raise ValueError(f"Image {image_id} not found")


# Read the image's raster entries
sample = dataset.read(int(idx))


# Find the mask
mask_path = sample.loc[
    sample["tortilla:id"] == "target",
    "internal:subfile"
].iloc[0]


with rasterio.open(mask_path) as src:
    mask = src.read(1)


# Remove padding
mask = mask[:509, -509:]


# Calculate percentages
total = mask.size

calculated = {
    "clear_percentage": np.sum(mask == 0) / total * 100,
    "thick_percentage": np.sum(mask == 1) / total * 100,
    "thin_percentage": np.sum(mask == 2) / total * 100,
    "cloud_shadow_percentage": np.sum(mask == 3) / total * 100
}


# Compare with metadata
metadata = dataset.loc[idx]


for column, value in calculated.items():
    print(f"{column}:")
    print(f" Calculated: {value:.2f}%")
    print(f" Metadata: {metadata[column]:.2f}%")
    print(f" Difference: {abs(value - metadata[column]):.2f}%")

# Add calculated percentages to selected_samples
for column, value in calculated.items():
    selected_samples.loc[0, f"calculated_{column}"] = value

# Save updated CSV
selected_samples.to_csv("data/selected_samples.csv", index=False)


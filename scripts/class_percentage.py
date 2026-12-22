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

columns = [
    "calculated_clear_percentage",
    "calculated_thick_percentage",
    "calculated_thin_percentage",
    "calculated_cloud_shadow_percentage"
]

selected_samples[columns] = np.nan

# Process every image from your selected sample
for row_idx, row in selected_samples.iterrows():

    image_id = row["tortilla:id"]

    # Find the image in the three datasets
    for split, ds in datasets.items():

        matches = ds.index[
            ds["tortilla:id"] == image_id
        ]

        if len(matches) > 0:
            dataset = ds
            idx = matches[0]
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

    # Calculate percentages for all four classes
    percentages = np.bincount(mask.ravel(), minlength=4) / mask.size * 100

    # Add calculated percentages to selected_samples
    selected_samples.loc[row_idx, [
        "calculated_clear_percentage",
        "calculated_thick_percentage",
        "calculated_thin_percentage",
        "calculated_cloud_shadow_percentage"
    ]] = percentages


# Save updated CSV
selected_samples.to_csv("data/selected_samples.csv", index=False)


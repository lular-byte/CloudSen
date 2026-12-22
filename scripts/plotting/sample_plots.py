import tacoreader
import pandas as pd
import numpy as np
import rasterio
from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.patches import Patch


# Load the three datasets
data_dir = Path(r"C:\Users\amelia.gonzalez\CloudSEN12\data")

datasets = {
    split: tacoreader.load(str(data_dir / f"{split}.taco"))
    for split in ["train", "validation", "test"]
}


selected_samples = pd.read_csv("data/selected_samples.csv", keep_default_na=False)

#samples to plot
columns = [
    "calculated_clear_percentage",
    "calculated_thick_percentage",
    "calculated_thin_percentage",
    "calculated_cloud_shadow_percentage"
]

samples = []

# Find one image with 70-80% of each class
for col in columns:

    matches = selected_samples[
        selected_samples[col].between(70, 90)
        & ~selected_samples["tortilla:id"].isin(
            [sample["tortilla:id"] for sample in samples]
        )
    ]

    if not matches.empty:
        samples.append(matches.iloc[0])


# Find one image with a balanced distribution
perc = 20

while perc >= 10:

    matches = selected_samples[
        (selected_samples[columns] >= perc).all(axis=1)
        & ~selected_samples["tortilla:id"].isin(
            [sample["tortilla:id"] for sample in samples]
        )
    ]

    if not matches.empty:
        samples.append(matches.iloc[0])
        break

    perc -= 5


# Create DataFrame with selected samples
samples_to_plot = pd.DataFrame(samples).reset_index(drop=True)

# Check selected images
print(samples_to_plot[["tortilla:id"] + columns])


# Cloud classes
class_names = ["Clear", "Thick cloud", "Thin cloud", "Cloud shadow"]

cmap = plt.get_cmap("okabe_ito_r")

for i, (_, row) in enumerate(samples_to_plot.iterrows()):

    image_id = row["tortilla:id"]

    # Find image in the three datasets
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

    # Read image entries
    sample = dataset.read(int(idx))

    image_path = sample.loc[
        sample["tortilla:id"] != "target",
        "internal:subfile"
    ].iloc[0]

    mask_path = sample.loc[
        sample["tortilla:id"] == "target",
        "internal:subfile"
    ].iloc[0]

    # Read satellite image
    with rasterio.open(image_path) as src:
        image = src.read()

    # Read mask
    with rasterio.open(mask_path) as src:
        mask = src.read(1)

    # Remove padding
    image = image[:, :509, -509:]
    mask = mask[:509, -509:]

    # Convert satellite image to RGB
    rgb = image[[3, 2, 1]].transpose(1, 2, 0)

    # Normalize RGB for display
    rgb = np.clip(rgb / 3000, 0, 1)

    # Create a separate figure for each sample
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))

    axes[0].imshow(rgb)
    axes[0].set_title("Sentinel-2 Image")
    axes[0].axis("off")

    axes[1].imshow(
        mask,
        cmap="okabe_ito_r",
        vmin=0,
        vmax=3,
        interpolation="nearest"
    )
    axes[1].set_title("Cloud Mask")
    axes[1].axis("off")

    # Legend with class names and calculated percentages
    legend_elements = [
        Patch(
            facecolor=cmap(j / 3),
            label=f"{class_names[j]}: {row[columns[j]]:.1f}%"
        )
        for j in range(4)
    ]

    fig.legend(
        handles=legend_elements,
        loc="lower center",
        ncol=4
    )

    fig.suptitle(f"Sample {i + 1}: {image_id}", fontsize=12)
    plt.savefig(f"images/sample_{i + 1}.png", dpi=300, bbox_inches="tight")
    plt.tight_layout(rect=[0, 0.1, 1, 0.93])
    plt.show()

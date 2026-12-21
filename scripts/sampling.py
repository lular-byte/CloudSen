import geopandas as gpd
import pandas as pd
import numpy as np

# 1. Read downloaded metadata
downloaded = gpd.read_parquet(
    "data/downloaded_cloudsen_metadata.parquet"
)

# 2. Set random seed for reproducibility
SEED = 42
rng = np.random.default_rng(SEED)

# 3. Keep all test and validation samples
selection = downloaded[
    downloaded["tortilla:data_split"].isin(["test", "validation"])
].copy()

# 4. Get training samples
training = downloaded[
    downloaded["tortilla:data_split"] == "train"
].copy()

# 5. Exclude Antarctica from training
training = training[
    training["equi_zone"] != "AN"
].copy()

# 6. Randomly select exactly 67 locations per zone
selected_locations = []

for zone, group in training.groupby("equi_zone"):

    # Get unique locations in this zone
    locations = group["roi_id"].drop_duplicates()

    # Randomly select 67 locations
    chosen_locations = locations.sample(
        n=67,
        random_state=42
    )

    # Store both zone and location ID
    selected_locations.extend(
        (zone, roi_id) for roi_id in chosen_locations
    )

# 7. Keep all training samples from selected locations
selected_pairs = pd.MultiIndex.from_tuples(
    selected_locations,
    names=["equi_zone", "roi_id"]
)

training_pairs = pd.MultiIndex.from_frame(
    training[["equi_zone", "roi_id"]]
)

selected_training = training[
    training_pairs.isin(selected_pairs)
].copy()

# 8. Combine selected training with all test and validation
selection = pd.concat(
    [selection, selected_training],
    ignore_index=True
)

# 9. Check selected locations per zone
print("\nSelected training locations per zone:")

print(
    selected_training.groupby("equi_zone")["roi_id"].nunique()
)

# 10. Check samples and locations per split
print("\nSelected samples per split:")

print(
    selection["tortilla:data_split"].value_counts()
)

print("\nNumber of locations per split:")

print(
    selection.groupby("tortilla:data_split")["roi_id"].nunique()
)


# 11. Save selection
selection.to_csv(
    "data/selected_samples.csv",
    index=False
)
print


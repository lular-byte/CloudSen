import geopandas as gpd
import tacoreader
import os
from pathlib import Path


# Load metadata
gdf = gpd.read_parquet("data/cloudsen_metadata.parquet")


# Select eligible records
eligible = gdf[
    (gdf["label_type"] == "high") &
    (gdf["real_proj_shape"] == 509)
].copy()


# Define the Git repository directory
PROJECT_DIR = Path(__file__).resolve().parent


# Get the download directory from an environment variable
download_path = os.environ.get("CLOUDSEN_DATA_DIR")


# Stop if no download directory was specified
if not download_path:
    raise ValueError(
        "CLOUDSEN_DATA_DIR is not set. "
        "Please specify where to download the dataset."
    )


# Convert the provided path into an absolute path
download_dir = Path(download_path).expanduser().resolve()


# Prevent downloading inside the Git repository
if download_dir == PROJECT_DIR or PROJECT_DIR in download_dir.parents:
    raise ValueError(
        "Download directory must be outside the Git repository."
    )


# Create the download directory if it doesn't exist
download_dir.mkdir(parents=True, exist_ok=True)


# Compile each data split separately
for split in ["train", "validation", "test"]:

    subset = eligible[
        eligible["tortilla:data_split"] == split
    ].copy()

    # Define the output file
    output = download_dir / f"{split}.taco"

    print(f"\nCompiling {split}: {len(subset)} records")
    print("Downloading to:", output)

    # Download and compile
    tacoreader.compile(
        dataframe=subset,
        output=str(output),
        nworkers=4
    )

    print(f"{split}: completed")


print("\nAll three splits compiled successfully.")


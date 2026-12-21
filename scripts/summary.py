import tacoreader
import pandas as pd

print(tacoreader.__version__)

dataset = tacoreader.load(
    "tacofoundation:cloudsen12-l1c"
)


gdf = dataset.to_geodataframe()
gdf.to_parquet("data/cloudsen_metadata.parquet")

years = pd.to_datetime(
    gdf["stac:time_start"],
    unit="s"
).dt.year

with open("outputs/dataset_summary.txt", "w", encoding="utf-8") as f:

    f.write("COUNTRIES\n")
    f.write(str(gdf["rai:admin0"].value_counts()))

    f.write("ZONES\n")
    f.write(str(gdf["equi_zone"].value_counts()))

    f.write("\n\nDATA SPLITS\n")
    f.write(str(gdf["tortilla:data_split"].value_counts()))

    f.write("\n\nLABEL TYPES\n")
    f.write(str(gdf["label_type"].value_counts()))

    f.write("\n\nYEARS\n")
    f.write(str(years.value_counts().sort_index()))

    f.write("\n\n===============================\n")

    f.write("FIRST EXAMPLE OF EACH COLUMN\n\n")

    f.writelines(f"{column}: {gdf[column].iloc[0]}\n" for column in gdf.columns)

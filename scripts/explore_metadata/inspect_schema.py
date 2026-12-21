from datasets import load_dataset_builder

builder = load_dataset_builder(
    "isp-uv-es/CloudSEN12Plus"
)

with open("outputs/inspect_schema.txt", "w") as f:
    f.writelines(f"{key}: {value}\n" for key, value in builder.info.__dict__.items())
from datasets import load_dataset

print("Loading dataset...")

ds = load_dataset(
    "isp-uv-es/CloudSEN12Plus",
    split="train",
    streaming=True
)

sample = next(iter(ds))

with open("outputs/data_explore", "w") as f:
    print("\nFIELDS:",file=f)
    for key in sample.keys():
        print(f" - {key}",file=f)

    print("\nSAMPLE CONTENT:",file=f)
    for key, value in sample.items():

        try:
            print(f"\n{key}",file=f)
            print(type(value),file=f)
            print(value,file=f)
        except Exception:
            print(f"{key}: cannot display",file=f)
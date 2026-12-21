import tacoreader
from pathlib import Path

# Directory containing the downloaded files
data_dir = Path(r"C:\Users\amelia.gonzalez\CloudSEN12\data")

# Expected number of records
expected = {
    "train": 8490,
    "validation": 535,
    "test": 975
}

for split, expected_count in expected.items():

    path = data_dir / f"{split}.taco"

    print(f"\nChecking {split}...")

    dataset = tacoreader.load(str(path))

    print(f"Records: {len(dataset)} (expected: {expected_count})")

    if len(dataset) != expected_count:
        print("WARNING: Unexpected number of records")

    failures = []

    for idx in dataset.index:
        try:
            dataset.read(int(idx))
        except Exception as e:
            failures.append((idx, str(e)))

    if not failures:
        print(f"SUCCESS: All {len(dataset)} records are readable")
    else:
        print(f"FAILED: {len(failures)} records could not be read")
        print("First failures:", failures[:5])


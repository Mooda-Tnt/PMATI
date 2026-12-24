import json
import os
import random
import sys

OUTPUT_FILE = "final_entries.json"
SAMPLE_SIZE = 6
RANDOM_SEED = 42
INPUT_FILE_COUNT = 8


def read_json(filename):
    """Read a JSON array or one JSON object per nonblank line."""
    with open(filename, encoding="utf-8-sig") as file:
        first = next((line.lstrip() for line in file if line.strip()), "")
        file.seek(0)
        if first.startswith("["):
            entries = json.load(file)
        else:
            entries = []
            for number, line in enumerate(file, 1):
                if line.strip():
                    try:
                        entries.append(json.loads(line))
                    except json.JSONDecodeError as error:
                        raise ValueError(f"Line {number}: {error}") from error
    return entries


def main(filenames):
    if len(filenames) != INPUT_FILE_COUNT:
        sys.exit("Usage: python select_random_entries_json.py file1.json file2.json "
                 "file3.json file4.json file5.json file6.json file7.json file8.json")
    if os.path.exists(OUTPUT_FILE):
        sys.exit(f"Error: {OUTPUT_FILE} already exists. Rename or move it first.")

    rng = random.Random(RANDOM_SEED)
    final_entries = []
    fields = None
    print("Random seed:", RANDOM_SEED)

    for filename in filenames:
        try:
            entries = read_json(filename)
        except (OSError, ValueError) as error:
            sys.exit(f"Error reading {filename}: {error}")

        print(f"{len(entries):,} records have been read from {filename}")

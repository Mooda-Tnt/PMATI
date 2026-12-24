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
    with open(filename, "r", encoding="utf-8-sig") as file:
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

    # Check command-line arguments.
    if len(filenames) != INPUT_FILE_COUNT:
        sys.exit(
            "Usage: python select_random_entries.py file1.json file2.json "
            "file3.json file4.json file5.json file6.json "
            "file7.json file8.json"
        )

    # Prevent accidental overwriting of an existing output file.
    if os.path.exists(OUTPUT_FILE):
        sys.exit(f"Error: {OUTPUT_FILE} already exists. Rename or move it first.")

    # Initialize the random number generator with a fixed seed.
    rng = random.Random(RANDOM_SEED)

    # Initialize the final sample and reference fields.
    final_entries = []
    fields = None

    print("Random seed:", RANDOM_SEED)
    print()

    # Process all eight input JSON files.
    for filename in filenames:

        # Read the JSON file into memory.
        try:
            entries = read_json(filename)
        except (OSError, ValueError) as error:
            sys.exit(f"Error reading {filename}: {error}")

        # Report the number of records read.
        print(f"{len(entries):,} records have been read from {filename}")

        # Validate the number of available entries.
        if len(entries) < SAMPLE_SIZE:
            sys.exit(
                f"Error: {filename} must contain at least {SAMPLE_SIZE} entries."
            )

        # Validate the structure and fields of every record.
        for number, record in enumerate(entries, start=1):

            if not isinstance(record, dict) or not record:
                sys.exit(
                    f"Error: Expected a nonempty JSON object "
                    f"in {filename}, record {number}."
                )

            # Establish the reference fields.
            if fields is None:
                fields = set(record)

            # Ensure all records contain the same fields.
            if record.keys() != fields:
                sys.exit(
                    f"Error: Different fields in {filename}, record {number}. "
                    f"Missing fields: {sorted(fields - record.keys())}. "
                    f"Extra fields: {sorted(record.keys() - fields)}."
                )

        # Randomly select six entries without replacement.
        selected = rng.sample(entries, SAMPLE_SIZE)

        # Add the selected entries to the final sample.
        final_entries.extend(selected)

        print(f"{len(selected)} records have been selected from {filename}")
        print()

        # Release memory before processing the next file.
        del entries

    # Validate the final sample size.
    expected_size = INPUT_FILE_COUNT * SAMPLE_SIZE

    if len(final_entries) != expected_size:
        sys.exit(
            f"Error: Expected {expected_size} final records, "
            f"found {len(final_entries)}."
        )

    # Randomly shuffle all 48 entries once.
    rng.shuffle(final_entries)

    # Save all selected entries as a JSON array.
    with open(OUTPUT_FILE, "x", encoding="utf-8") as file:
        json.dump(final_entries, file, ensure_ascii=False, indent=2)
        file.write("\n")

    # Report the final results.
    print("Random seed:", RANDOM_SEED)
    print("Total input files:", INPUT_FILE_COUNT)
    print("Selected entries per file:", SAMPLE_SIZE)
    print("Total entries in output file:", len(final_entries))
    print("Output file:", OUTPUT_FILE)


if __name__ == "__main__":
    main(sys.argv[1:])

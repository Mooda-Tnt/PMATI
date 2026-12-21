import csv
import random
import os
import sys
import json
import re

# Increase the maximum allowed CSV field size.
csv.field_size_limit(10_000_000)

OUTPUT_FILE = "final_entries.csv"
SAMPLE_SIZE = 6
RANDOM_SEED = 42
INPUT_FILE_COUNT = 8

# Set a fixed seed.
random.seed(RANDOM_SEED)

def read_csv(filename):
    with open(filename, "r", encoding="utf-8-sig", newline="") as file:
        reader = csv.reader(file, strict=True)
        header = next(reader)
        entries = []

        for record_number, row in enumerate(reader, start=1):
            if len(row) != len(header):
                sys.exit(
                    f"Error: Invalid record {record_number} in {filename}. "
                    f"Expected {len(header)} fields, found {len(row)}."
                )

            entries.append(row)

    return header, entries

def normalize_labels(header, entries):
    # Identify indexed label columns.
    label_columns = []

    for index, name in enumerate(header):
        match = re.fullmatch(r"label\[(\d+)\]", name)

        if match:
            label_columns.append((int(match.group(1)), index))

    # Leave already normalized files unchanged.
    if not label_columns:
        return header, entries

    # Preserve the original label order.
    label_columns.sort()

    # Identify non-label columns.
    label_indices = {index for _, index in label_columns}

    other_indices = [
        index for index in range(len(header))
        if index not in label_indices
    ]

    new_header = [header[index] for index in other_indices] + ["label"]

    normalized_entries = []

    for row in entries:
        # Preserve all label positions, including empty values.
        labels = [""] * (label_columns[-1][0] + 1)

        for label_position, column_index in label_columns:
            labels[label_position] = row[column_index]

        new_row = [row[index] for index in other_indices]

        # Serialize labels without truncating or modifying their values.
        new_row.append(json.dumps(labels, ensure_ascii=False))

        normalized_entries.append(new_row)

    return new_header, normalized_entries

# Check command-line arguments.
if len(sys.argv) != INPUT_FILE_COUNT + 1:
    sys.exit("Usage: python select_entries.py file1.csv file2.csv "
             "file3.csv file4.csv file5.csv file6.csv "
             "file7.csv file8.csv")

# Prevent accidental overwriting of an existing output file.
if os.path.exists(OUTPUT_FILE):
    sys.exit(f"Error: {OUTPUT_FILE} already exists. Rename or move it first.")

# Initialize the final sample and reference header.
final_entries = []
reference_header = None

print("Random seed:", RANDOM_SEED)
print()

# Process all eight input CSV files.
for filename in sys.argv[1:]:

    # Read the entire CSV file into memory.
    header, entries = read_csv(filename)

    # Report the number of records read.
    print(f"{len(entries):,} records have been read from {filename}")

    # Normalize label columns.
    header, entries = normalize_labels(header, entries)

    # Establish or validate the reference header.
    if reference_header is None:
        reference_header = header
    elif header != reference_header:
        sys.exit(f"Error: Different column headers in {filename}.")

    # Validate the number of available entries.
    if len(entries) < SAMPLE_SIZE:
        sys.exit(f"Error: {filename} must contain at least 6 entries.")

    # Randomly select six entries without replacement.
    selected = random.sample(entries, SAMPLE_SIZE)

    # Add the selected entries to the final sample.
    final_entries.extend(selected)

    print(f"{len(selected)} records have been selected from {filename}")
    print()

# Validate the final sample size.
expected_size = INPUT_FILE_COUNT * SAMPLE_SIZE

if len(final_entries) != expected_size:
    sys.exit(f"Error: Expected {expected_size} final records, "
             f"found {len(final_entries)}.")

# Randomly shuffle all 48 entries once.
random.shuffle(final_entries)

# Save all entries to the output CSV.
with open(OUTPUT_FILE, "x", encoding="utf-8", newline="") as file:
    writer = csv.writer(file)
    writer.writerow(reference_header)
    writer.writerows(final_entries)

print("Random seed:", RANDOM_SEED)
print("Total input files:", INPUT_FILE_COUNT)
print("Selected entries per file:", SAMPLE_SIZE)
print("Total entries in output file:", len(final_entries))
print("Output file:", OUTPUT_FILE)

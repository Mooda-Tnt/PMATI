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
if len(sys.argv) != 3:
    sys.exit("Usage: python select_entries.py file1.csv file2.csv")

# Read the two input CSV files.
header1, entries1 = read_csv(sys.argv[1])
header2, entries2 = read_csv(sys.argv[2])

# Report the number of records read from each input file.
print(f"{len(entries1):,} records have been read from {sys.argv[1]}")
print(f"{len(entries2):,} records have been read from {sys.argv[2]}")

# Normalize label columns.
header1, entries1 = normalize_labels(header1, entries1)
header2, entries2 = normalize_labels(header2, entries2)

# Validate column headers.
if header1 != header2:
    sys.exit("Error: CSV files have different column headers.")

# Validate the number of available entries.
if len(entries1) < SAMPLE_SIZE or len(entries2) < SAMPLE_SIZE:
    sys.exit("Error: Each CSV must contain at least 6 entries.")

# Randomly select 6 entries from each file.
selected1 = random.sample(entries1, SAMPLE_SIZE)
selected2 = random.sample(entries2, SAMPLE_SIZE)

# Combine the selected entries.
final_entries = selected1 + selected2

# Preserve existing entries if the output file already exists.
if os.path.exists(OUTPUT_FILE) and os.path.getsize(OUTPUT_FILE) > 0:
    existing_header, existing_entries = read_csv(OUTPUT_FILE)

    if existing_header != header1:
        sys.exit("Error: Output file has different column headers.")

    final_entries.extend(existing_entries)

# Randomly shuffle all entries.
random.shuffle(final_entries)

# Save all entries to the output CSV.
with open(OUTPUT_FILE, "w", encoding="utf-8", newline="") as file:
    writer = csv.writer(file)
    writer.writerow(header1)
    writer.writerows(final_entries)

print("Random seed:", RANDOM_SEED)
print("Selected entries from file 1:", len(selected1))
print("Selected entries from file 2:", len(selected2))
print("Total entries in output file:", len(final_entries))
print("Output file:", OUTPUT_FILE)

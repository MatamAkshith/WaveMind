import csv
from collections import Counter

FILE_PATH = "data/emotion_eval.csv"

VALID_LABELS = {
    "anger", "disgust", "fear", "joy",
    "neutral", "sadness", "surprise"
}

with open(FILE_PATH, "r", encoding="utf-8", newline="") as file:
    reader = csv.DictReader(file)

    required_columns = {"text", "expected_emotion", "category"}

    if set(reader.fieldnames or []) != required_columns:
        raise ValueError(f"Incorrect CSV columns: {reader.fieldnames}")

    rows = list(reader)

errors = []
seen_texts = set()
label_counts = Counter()
category_counts = Counter()

for index, row in enumerate(rows, start=2):
    text = row["text"].strip()
    label = row["expected_emotion"].strip().lower()
    category = row["category"].strip()

    if not text:
        errors.append(f"Row {index}: Missing text")

    if label not in VALID_LABELS:
        errors.append(f"Row {index}: Invalid label '{label}'")

    if not category:
        errors.append(f"Row {index}: Missing category")

    normalized_text = text.lower()

    if normalized_text in seen_texts:
        errors.append(f"Row {index}: Duplicate sentence")

    seen_texts.add(normalized_text)
    label_counts[label] += 1
    category_counts[category] += 1

print(f"\nTotal examples: {len(rows)}")
print("\nEmotion distribution:")

for label in sorted(VALID_LABELS):
    print(f"{label:10} : {label_counts[label]}")

print("\nCategory distribution:")

for category, count in sorted(category_counts.items()):
    print(f"{category:15} : {count}")

print("\nValidation results:")

if errors:
    for error in errors:
        print("ERROR:", error)
    raise SystemExit("Dataset validation failed.")

if len(rows) != 70:
    raise SystemExit(f"Expected 70 examples, found {len(rows)}")

if any(label_counts[label] != 10 for label in VALID_LABELS):
    raise SystemExit("Emotion distribution is not balanced.")

print("SUCCESS: Dataset structure and distribution are valid.")

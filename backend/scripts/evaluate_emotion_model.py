import csv
import torch
from collections import defaultdict
from transformers import pipeline
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)

MODEL_NAME = "j-hartmann/emotion-english-distilroberta-base"
DATASET_PATH = "data/emotion_eval.csv"

LABELS = [
    "anger", "disgust", "fear", "joy",
    "neutral", "sadness", "surprise"
]

# Load evaluation dataset
with open(DATASET_PATH, "r", encoding="utf-8", newline="") as file:
    dataset = list(csv.DictReader(file))

texts = [row["text"].strip() for row in dataset]
expected = [row["expected_emotion"].strip().lower() for row in dataset]
categories = [row["category"].strip() for row in dataset]

# Load classifier
device = "mps" if torch.backends.mps.is_available() else "cpu"
print(f"Loading model on: {device}")

classifier = pipeline(
    "text-classification",
    model=MODEL_NAME,
    device=device
)

# Run predictions
predictions = classifier(texts, batch_size=8)
predicted = [item["label"].lower() for item in predictions]

# Individual results
print("\nINDIVIDUAL PREDICTIONS")
print("-" * 70)

for text, actual, prediction, result in zip(
    texts, expected, predicted, predictions
):
    status = "PASS" if actual == prediction else "WRONG"
    print(f"[{status}] {text}")
    print(
        f"  Expected: {actual} | Predicted: {prediction} "
        f"| Confidence: {result['score']:.4f}"
    )

# Overall metrics
print("\nOVERALL RESULTS")
print("-" * 70)
print(f"Total examples: {len(texts)}")
print(f"Correct predictions: {sum(a == p for a, p in zip(expected, predicted))}")
print(f"Accuracy: {accuracy_score(expected, predicted):.2%}")

print("\nCLASSIFICATION REPORT")
print("-" * 70)
print(classification_report(
    expected,
    predicted,
    labels=LABELS,
    target_names=LABELS,
    zero_division=0
))

print("CONFUSION MATRIX")
print("-" * 70)
print("Label order:", LABELS)
print(confusion_matrix(expected, predicted, labels=LABELS))

# Category-level results
print("\nCATEGORY-LEVEL ACCURACY")
print("-" * 70)

category_results = defaultdict(list)

for category, actual, prediction in zip(categories, expected, predicted):
    category_results[category].append(actual == prediction)

for category, results in sorted(category_results.items()):
    correct = sum(results)
    print(
        f"{category}: {correct}/{len(results)} "
        f"({correct / len(results):.2%})"
    )

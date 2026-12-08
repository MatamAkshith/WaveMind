
import time
import torch
from transformers import pipeline

MODEL_NAME = "j-hartmann/emotion-english-distilroberta-base"

device = "mps" if torch.backends.mps.is_available() else "cpu"

print(f"Device: {device}")

load_start = time.perf_counter()

classifier = pipeline(
    "text-classification",
    model=MODEL_NAME,
    device=device,
)

if device == "mps":
    torch.mps.synchronize()

load_time = time.perf_counter() - load_start

sentences = [
    "I'm feeling really low today.",
    "Yaar, everything is getting overwhelming.",
    "I'm genuinely happy with how things went.",
    "I'm worried about my upcoming exams.",
]

# Warm-up
classifier("This is a warm-up sentence.")

if device == "mps":
    torch.mps.synchronize()

start = time.perf_counter()

for sentence in sentences:
    result = classifier(sentence)[0]
    print(
        f"{sentence}\n"
        f"Emotion: {result['label']} | "
        f"Confidence: {result['score']:.4f}\n"
    )

if device == "mps":
    torch.mps.synchronize()

inference_time = time.perf_counter() - start

print(f"Model loading time: {load_time:.3f}s")
print(f"Total inference time: {inference_time:.3f}s")
print(f"Average per sentence: {inference_time / len(sentences):.3f}s")

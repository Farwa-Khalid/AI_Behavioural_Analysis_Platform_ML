
from transformers import pipeline

from shared_utils.compact_enrichment import (
    generate_compact_enriched_text
)


# ==========================================
# LOAD PRETRAINED GOEMOTIONS MODEL
# ==========================================

print("Loading GoEmotions model...")

classifier = pipeline(
    "text-classification",
    model="SamLowe/roberta-base-go_emotions",
    top_k=None
)

print("Emotion model loaded successfully!")


# ==========================================
# EMOTION CLASSIFICATION
# ==========================================

def classify_text(text):

    if not isinstance(text, str):
        raise TypeError("Input must be a string.")

    if not text.strip():
        raise ValueError("Text cannot be empty.")

    results = classifier(text)[0]

    results = sorted(
        results,
        key=lambda item: item["score"],
        reverse=True
    )

    predictions = []

    for item in results[:3]:

        predictions.append({
            "label": item["label"],
            "score": round(float(item["score"]), 4)
        })

    return predictions


# ==========================================
# MAIN EMOTION DETECTION FUNCTION
# ==========================================

def detect_emotions(text):

    if not isinstance(text, str):
        raise TypeError("Input must be a string.")

    if not text.strip():
        raise ValueError("Text cannot be empty.")

    # Step 1: Generate E3 compact enriched text

    enrichment_result = generate_compact_enriched_text(text)

    enriched_text = enrichment_result["compact_enriched_text"]

    # Step 2: Classify enriched text

    predictions = classify_text(enriched_text)

    # Step 3: Prepare final response

    return {
        "module": "emotion",

        "original_text": text,

        "enriched_text": enriched_text,

        "predictions": predictions,

        "context_phrases": enrichment_result["context_phrases"],

        "enrichment_metadata": enrichment_result["metadata"]
    }

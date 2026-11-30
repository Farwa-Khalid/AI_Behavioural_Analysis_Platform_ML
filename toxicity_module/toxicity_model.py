from detoxify import Detoxify
from transformers import pipeline

# 1. Load both models
tox_model = Detoxify("original")

sarcasm_pipeline = pipeline(
    "text-classification", 
    model="cardiffnlp/twitter-roberta-base-irony"
)

def detect_toxicity(text):
    # --- Toxicity Prediction ---
    results = tox_model.predict(text)
    predictions = []
    for label, score in results.items():
        predictions.append({
            "label": label,
            "score": round(float(score), 4)
        })
    predictions = sorted(predictions, key=lambda x: x["score"], reverse=True)
    
    # --- Sarcasm/Irony Prediction ---
    sarcasm_result = sarcasm_pipeline(text)[0]
    sarcasm_label = sarcasm_result['label']
    sarcasm_score = round(float(sarcasm_result['score']), 4)
    
    
    print(f"\n--- SARCASM DEBUG ---")
    print(f"Text: {text}")
    print(f"Model Output Label: {sarcasm_label}")
    print(f"Model Output Score: {sarcasm_score}")
    print(f"---------------------\n")
    

    is_sarcastic = False
    if sarcasm_label.lower() == 'irony' and sarcasm_score > 0.5:
        is_sarcastic = True

    return {
        "module": "toxicity",
        "predictions": predictions,
        "is_sarcastic": is_sarcastic,
        "sarcasm_score": sarcasm_score if is_sarcastic else 0
    }
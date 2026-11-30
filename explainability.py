from transformers import AutoModelForSequenceClassification, AutoTokenizer, pipeline
from transformers_interpret import SequenceClassificationExplainer

# Cache explainers so they load only once (saves RAM and time)
_explainers = {}

MODELS = {
    "sentiment": "distilbert-base-uncased-finetuned-sst-2-english",
    "toxicity": "unitary/toxic-bert",
    "emotion": "SamLowe/roberta-base-go_emotions",
}

def _get_explainer(module: str):
    if module not in _explainers:
        print(f"Loading SHAP explainer for {module}...")
        model_name = MODELS[module]
        model = AutoModelForSequenceClassification.from_pretrained(model_name)
        tokenizer = AutoTokenizer.from_pretrained(model_name)
        _explainers[module] = SequenceClassificationExplainer(model, tokenizer)
    return _explainers[module]

def explain(module: str, text: str):
    if module not in MODELS:
        raise ValueError(f"Explainability not supported for {module}")
    if not text or not text.strip():
        raise ValueError("Empty text")
    
    # 1. Get base prediction
    clf = pipeline("text-classification", model=MODELS[module], top_k=None)
    predictions = clf(text)
    top_pred = predictions[0][0] if isinstance(predictions[0], list) else predictions[0]
    label = top_pred["label"]
    confidence = top_pred["score"]
    
    # 2. Get word attributions using SHAP
    explainer = _get_explainer(module)
    try:
        word_attributions = explainer(text, class_name=label)
    except Exception as e:
        return {"prediction": label, "confidence": round(confidence, 3), "attributions": [], "error": str(e)}
    
        # 3. Format for frontend (sort strongest to weakest)
    sorted_attr = sorted(word_attributions, key=lambda x: abs(x[1]), reverse=True)
    
    attributions = [
        {"word": word, "contribution": round(float(score), 4), "direction": "toward" if score > 0 else "away"}
        for word, score in sorted_attr 
        if abs(score) > 0.01 and word not in ["[UNK]", "[CLS]", "[SEP]"]  
    ]
    
    return {"prediction": label, "confidence": round(float(confidence), 3), "attributions": attributions}
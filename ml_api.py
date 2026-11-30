"""
JSON API wrapper for the ML modules.
Runs on port 5000. Called by the main FastAPI backend.
"""

import uuid
import os
from flask import Flask, request, jsonify
from dotenv import load_dotenv

load_dotenv()

# ==========================================
# NAYA RAG CHATBOT IMPORTS
# ==========================================
from rag.assessment.assessment_state import (
    create_assessment_state, add_user_response, apply_extracted_evidence, update_model_output
)
from rag.assessment.evidence_extractor import extract_behavioral_evidence
from rag.assessment.adaptive_controller import get_next_assessment_objective
from rag.retrieval.semantic_retriever import retrieve_semantic_passages
from rag.llm.llm_question_generator import generate_follow_up_question

from emotion_module.emotion_model import detect_emotions
from sentiment_module.sentiment_model import detect_sentiment, explain_sentiment
from toxicity_module.toxicity_model import detect_toxicity
from neuroticism_module.neuroticism_model import predict_neuroticism
from explainability import explain as explain_prediction

# ==========================================

app = Flask(__name__)
rag_conversation_states = {}

# ==========================================
# NAYA FUNCTION: Score Calculate Karne Ke Liye
# ==========================================
def format_final_result(state):
    final_neurotic = 0
    final_confidence = 0
    if state.get("model_output", {}).get("neurotic_probability") is not None:
        final_neurotic = round(state["model_output"]["neurotic_probability"] * 100)
        if state["model_output"].get("confidence") is not None:
            final_confidence = round(state["model_output"]["confidence"] * 100)
    
    return {
        "neurotic_score": final_neurotic,
        "confidence": final_confidence,
        "prediction": "Neurotic" if final_neurotic > 50 else "Non-Neurotic"
    }
# ==========================================

# ================= TEXT ANALYSIS =================
@app.route("/api/analyze", methods=["POST"])
def api_analyze():
    data = request.get_json(silent=True) or {}
    text = (data.get("text") or "").strip()
    if not text:
        return jsonify({"error": "Missing 'text' field"}), 400
    return jsonify({"neuroticism": predict_neuroticism(text)})

# ================= RAG CHATBOT =================
@app.route("/api/chatbot/start", methods=["POST"])
def api_chatbot_start():
    state = create_assessment_state()
    conversation_id = str(uuid.uuid4())
    rag_conversation_states[conversation_id] = state
    
    objective_dict = get_next_assessment_objective(state)
    
    if not objective_dict:
        objective_dict = {
            "objective": "Start the assessment by asking the user how they have been feeling recently, specifically exploring if they experience any stress, worry, or overthinking."
        }
        
    try:
        passages = retrieve_semantic_passages(objective_dict["objective"])
    except Exception as e:
        print(f"Retrieval error: {e}")
        passages = []
        
    try:
        question = generate_follow_up_question(
            objective=objective_dict["objective"],
            retrieved_passages=passages,
            latest_response=None,
            conversation_history=[]
        )
    except Exception as e:
        print(f"LLM Generation error: {e}")
        question = "Can you tell me more about how you usually feel in stressful situations?"
        
    intro_msg = "Hi! I'd like to understand how you usually experience different situations. Let's start."

    return jsonify({
        "conversation_id": conversation_id,
        "message": intro_msg,
        "question": question,
        "phase": "initial_assessment",
    })

@app.route("/api/chatbot/message", methods=["POST"])
def api_chatbot_message():
    data = request.get_json(silent=True) or {}
    conversation_id = data.get("conversation_id")
    user_message = (data.get("message") or "").strip()
    
    state = rag_conversation_states.get(conversation_id)
    if not state:
        return jsonify({"error": "Conversation not found"}), 404
        
    add_user_response(state, user_message)

    # 1. CHECK STOP KEYWORDS FIRST
    stop_keywords = ["stop", "end", "quit", "exit", "finish", "i want to end", "stop session", "end session", "i don't want to continue"]
    user_message_lower = user_message.lower()
    
    if any(keyword in user_message_lower for keyword in stop_keywords):
        return jsonify({
            "conversation_id": conversation_id,
            "phase": "assessment_complete",
            "message": "I understand. We have ended the session early. Here are your results based on what we gathered so far.",
            "question": None,
            "recommendations": [],
            "result": format_final_result(state) # <--- YEH FIX HAI
        })

    evidence = extract_behavioral_evidence(user_message)
    apply_extracted_evidence(state, evidence)
    
    try:
        ml_result = predict_neuroticism(user_message)
        update_model_output(
            state,
            neurotic_probability=ml_result["neurotic_probability"]/100.0,
            non_neurotic_probability=ml_result["non_neurotic_probability"]/100.0,
            confidence=ml_result.get("confidence", 0.0)/100.0
        )
    except Exception as e:
        print(f"ML model scoring failed: {e}")
    
    objective_dict = get_next_assessment_objective(state)
    
    if not objective_dict:
        if state["conversation"]["turn_count"] < 4:
            objective_dict = {
                "objective": "The user's previous answer was too short. Ask a clarifying question about their feelings, stress, or daily life to gather more evidence."
            }
        else:
            return jsonify({
                "conversation_id": conversation_id,
                "phase": "assessment_complete",
                "message": "Thank you. We have gathered enough information for the assessment.",
                "question": None,
                "recommendations": [],
                "result": format_final_result(state) # <--- YEH FIX HAI
            })
        
    try:
        passages = retrieve_semantic_passages(objective_dict["objective"])
    except Exception:
        passages = []
        
    try:
        current_topic = state["conversation"].get("current_topic")
        question = generate_follow_up_question(
            objective=objective_dict["objective"],
            retrieved_passages=passages,
            current_concern=current_topic,
            latest_response=user_message,
            conversation_history=state["conversation"].get("recent_responses", [])
        )
    except Exception as e:
        print(f"LLM Error: {e}")
        question = "Could you tell me a bit more about that?"

    return jsonify({
        "conversation_id": conversation_id,
        "phase": "initial_assessment",
        "message": "Thank you for sharing that.",
        "question": question,
        "result": state
    })

@app.route("/api/chatbot/action", methods=["POST"])
def api_chatbot_action():
    return jsonify({"status": "success", "message": "Action acknowledged in RAG flow."})

# ================= HEALTH =================
@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "service": "ml-api"})

# ================= EMOTION =================
@app.route("/api/analyze/emotion", methods=["POST"])
def api_analyze_emotion():
    data = request.get_json(silent=True) or {}
    text = (data.get("text") or "").strip()
    if not text:
        return jsonify({"error": "Missing 'text' field"}), 400
    try:
        result = detect_emotions(text)
        return jsonify({"emotion": result})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ================= SENTIMENT =================
@app.route("/api/analyze/sentiment", methods=["POST"])
def api_analyze_sentiment():
    data = request.get_json(silent=True) or {}
    text = (data.get("text") or "").strip()
    if not text:
        return jsonify({"error": "Missing 'text' field"}), 400
    try:
        result = detect_sentiment(text)
        return jsonify({"sentiment": result})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/explain/sentiment", methods=["POST"])
def api_explain_sentiment():
    data = request.get_json(silent=True) or {}
    text = (data.get("text") or "").strip()
    if not text:
        return jsonify({"error": "Missing 'text' field"}), 400
    try:
        result = explain_sentiment(text) 
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ================= TOXICITY =================
@app.route("/api/analyze/toxicity", methods=["POST"])
def api_analyze_toxicity():
    data = request.get_json(silent=True) or {}
    text = (data.get("text") or "").strip()
    if not text:
        return jsonify({"error": "Missing 'text' field"}), 400
    try:
        result = detect_toxicity(text)
        return jsonify({"toxicity": result})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ================= EXPLAINABILITY ENDPOINT =================
@app.route("/api/explain/<module>", methods=["POST"])
def api_explain(module):
    data = request.get_json(silent=True) or {}
    text = (data.get("text") or "").strip()
    
    if not text:
        return jsonify({"error": "Missing 'text' field"}), 400
    
    if module not in ("sentiment", "toxicity", "emotion"):
        return jsonify({"error": f"Explainability not supported for module: {module}"}), 400
        
    try:
        result = explain_prediction(module, text)
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
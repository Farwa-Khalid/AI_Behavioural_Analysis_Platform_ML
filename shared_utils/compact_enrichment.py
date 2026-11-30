
import re

from shared_utils.enrichment import generate_enriched_text


# ==========================================
# ACADEMIC STRESS KEYWORDS
# ==========================================

STRESS_KEYWORDS = {
    "exam", "exams",
    "test", "tests",
    "assignment", "assignments",
    "deadline", "deadlines",
    "homework",
    "studying", "study"
}


# ==========================================
# HELPER: FIND KEYWORDS IN ORIGINAL TEXT
# ==========================================

def find_stress_keywords(text):

    words = set()

    for keyword in STRESS_KEYWORDS:

        pattern = r"\b" + re.escape(keyword) + r"\b"

        if re.search(pattern, text, re.IGNORECASE):
            words.add(keyword)

    return words


# ==========================================
# MAIN COMPACT ENRICHMENT FUNCTION
# ==========================================

def generate_compact_enriched_text(text):

    if not isinstance(text, str):
        raise TypeError("Input must be a string.")

    if not text.strip():
        raise ValueError("Text cannot be empty.")

    # Step 1: Generate detailed interpretation metadata

    result = generate_enriched_text(text)

    metadata = result["metadata"]

    context_phrases = []

    # Step 2: Collect selected slang meanings

    for item in metadata["slang_interpretations"]:

        meaning = item.get("selected_interpretation")

        if meaning and meaning not in context_phrases:
            context_phrases.append(meaning)

    # Step 3: Collect selected emoji meanings

    for item in metadata["emoji_interpretations"]:

        meaning = item.get("selected_interpretation")

        if meaning and meaning not in context_phrases:
            context_phrases.append(meaning)

    # Step 4: Detect academic stress directly from original text

    matched_stress_keywords = find_stress_keywords(text)

    if matched_stress_keywords:

        if "academic stress" not in context_phrases:
            context_phrases.append("academic stress")

    # Step 5: Detect repeated emojis

    repeated_emojis = [
        emoji_character
        for emoji_character, count
        in metadata["emoji_counts"].items()
        if count > 1
    ]

    if repeated_emojis:

        if "repeated emoji emphasis" not in context_phrases:
            context_phrases.append("repeated emoji emphasis")

    # Step 6: Generate compact enriched text

    if context_phrases:

        compact_context = ", ".join(context_phrases)

        compact_text = (
            f"{text} Context: {compact_context}."
        )

    else:

        compact_text = text

    # Step 7: Return structured result

    return {
        "original_text": text,
        "compact_enriched_text": compact_text,
        "context_phrases": context_phrases,
        "metadata": metadata
    }

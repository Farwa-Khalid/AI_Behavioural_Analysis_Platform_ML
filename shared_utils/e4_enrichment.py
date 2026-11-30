
from shared_utils.compact_enrichment import (
    generate_compact_enriched_text
)


def generate_e4_enriched_text(text):

    # Step 1: Generate existing E3 representation
    e3_result = generate_compact_enriched_text(text)

    metadata = e3_result["metadata"]

    # Step 2: Preserve all existing E3 context
    context_phrases = list(
        e3_result["context_phrases"]
    )

    # Step 3: Preserve selected slang meanings
    for item in metadata["slang_interpretations"]:

        meaning = item.get("selected_interpretation")

        if meaning and meaning not in context_phrases:
            context_phrases.append(meaning)

    # Step 4: Preserve all selected emoji meanings
    for item in metadata["emoji_interpretations"]:

        meaning = item.get("selected_interpretation")

        if meaning and meaning not in context_phrases:
            context_phrases.append(meaning)

    # Step 5: Generate E4 text
    if context_phrases:

        context = ", ".join(context_phrases)

        enriched_text = (
            f"{text} Context: {context}."
        )

    else:
        enriched_text = text

    return {
        "original_text": text,
        "e4_enriched_text": enriched_text,
        "context_phrases": context_phrases,
        "metadata": metadata
    }

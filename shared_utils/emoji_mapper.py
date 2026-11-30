
import json
import emoji
from pathlib import Path


# ==========================================
# MAPPING FILE LOCATION
# ==========================================

MAPPING_FILE = (
    Path(__file__).parent / "mappings" / "emojis.json"
)


# ==========================================
# LOAD AND VALIDATE EMOJI MAPPINGS
# ==========================================

def load_emoji_map():

    with open(MAPPING_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    # Validate JSON structure
    if not isinstance(data, dict):
        raise ValueError(
            "Emoji JSON must contain an object."
        )

    # Validate individual emoji mappings
    for emoji_character, meanings in data.items():

        if (
            not isinstance(emoji_character, str)
            or not emoji_character.strip()
        ):
            raise ValueError(
                "Invalid emoji key in JSON."
            )

        if (
            not isinstance(meanings, list)
            or not meanings
            or not all(
                isinstance(item, str) and item.strip()
                for item in meanings
            )
        ):
            raise ValueError(
                f"Invalid or empty interpretations for emoji: "
                f"{emoji_character}"
            )

    return data


# Load mappings once when module is imported
GENZ_MAP = load_emoji_map()


# ==========================================
# DETECT EMOJIS IN TEXT
# ==========================================

def detect_emojis(text):

    if not isinstance(text, str):
        raise TypeError(
            "Input must be a string."
        )

    detected_emojis = []

    # Find all emojis in the input text
    emoji_matches = emoji.emoji_list(text)

    for match in emoji_matches:

        emoji_character = match["emoji"]

        # Get standard Unicode description
        shortcode = emoji.demojize(
            emoji_character,
            language="en"
        )

        standard_meaning = (
            shortcode.strip(":").replace("_", " ")
        )

        # Get custom Gen Z interpretations
        genz_meanings = GENZ_MAP.get(
            emoji_character,
            []
        )

        detected_emojis.append({

            "emoji": emoji_character,

            "shortcode": shortcode,

            "standard_meaning": standard_meaning,

            "genz_interpretations": genz_meanings,

            "start": match["match_start"],

            "end": match["match_end"]

        })

    return detected_emojis



# GENZ_EMOJI_MAP = {
#     "💀": [
#         "shocked",
#         "overwhelmed",
#         "laughing",
#         "disbelief"
#     ],

#     "😭": [
#         "crying",
#         "emotional",
#         "laughing",
#         "frustration",
#         "disbelief"
#     ],

#     "😂": [
#         "laughing",
#         "amusement"
#     ],

#     "🔥": [
#         "amazing",
#         "exciting",
#         "excellent"
#     ],

#     "❤️": [
#         "love",
#         "affection"
#     ],

#     "😡": [
#         "anger",
#         "frustration"
#     ],

#     "🙏": [
#         "please",
#         "gratitude",
#         "hope",
#         "request"
#     ],

#     "🤡": [
#         "foolish",
#         "embarrassing",
#         "self-mockery"
#     ],

#     "🗿": [
#         "deadpan",
#         "stoic",
#         "absurd reaction"
#     ],

#     "👀": [
#         "watching",
#         "interested",
#         "suspicious"
#     ],

#     "✨": [
#         "emphasis",
#         "excitement",
#         "aesthetic emphasis"
#     ],

#     "💅": [
#         "confidence",
#         "attitude",
#         "emphasis"
#     ],

#     "🥲": [
#         "emotional",
#         "bittersweet",
#         "pretending to be okay"
#     ]
# }


# def detect_emojis(text):
#     """
#     Detect emojis present in the original text.

#     Returns:
#         A list of dictionaries containing:
#         - emoji
#         - possible meanings
#         - count
#     """

#     if not isinstance(text, str):
#         return []

#     detected = []

#     emoji_items = emoji.emoji_list(text)

#     for item in emoji_items:

#         emoji_character = item["emoji"]

#         # Only add emojis that we have specifically
#         # defined Gen-Z interpretations for.
#         if emoji_character in GENZ_EMOJI_MAP:

#             detected.append({
#                 "emoji": emoji_character,
#                 "possible_meanings": GENZ_EMOJI_MAP[
#                     emoji_character
#                 ]
#             })

#     return detected


# def count_emojis(text):
#     """
#     Count each supported Gen-Z emoji in the text.
#     """

#     if not isinstance(text, str):
#         return {}

#     counts = {}

#     emoji_items = emoji.emoji_list(text)

#     for item in emoji_items:

#         emoji_character = item["emoji"]

#         if emoji_character in GENZ_EMOJI_MAP:

#             counts[emoji_character] = (
#                 counts.get(emoji_character, 0) + 1
#             )

#     return counts


# def analyze_emojis(text):
#     """
#     Analyze emoji presence and repetition.

#     Returns:
#         A dictionary containing:
#         - detected_emojis
#         - emoji_counts
#         - repeated_emojis
#         - emoji_intensity
#     """

#     if not isinstance(text, str):
#         return {
#             "detected_emojis": [],
#             "emoji_counts": {},
#             "repeated_emojis": [],
#             "emoji_intensity": "none"
#         }

#     detected = detect_emojis(text)
#     counts = count_emojis(text)

#     repeated = []

#     for emoji_character, count in counts.items():

#         if count > 1:
#             repeated.append({
#                 "emoji": emoji_character,
#                 "count": count
#             })

#     total_count = sum(counts.values())

#     if total_count == 0:
#         intensity = "none"

#     elif total_count == 1:
#         intensity = "single"

#     elif total_count <= 3:
#         intensity = "moderate"

#     else:
#         intensity = "high"

#     return {
#         "detected_emojis": detected,
#         "emoji_counts": counts,
#         "repeated_emojis": repeated,
#         "emoji_intensity": intensity
#     }


# def replace_emojis(text):
#     """
#     Backward-compatible emoji replacement function.

#     This function is kept temporarily so existing project code
#     does not break.

#     It converts only our known emojis into their possible
#     meanings rather than forcing one fixed interpretation.
#     """

#     if not isinstance(text, str):
#         return text

#     result = text

#     for emoji_character, meanings in GENZ_EMOJI_MAP.items():

#         meaning_text = " ".join(meanings)

#         result = result.replace(
#             emoji_character,
#             f" {meaning_text} "
#         )

#     return result

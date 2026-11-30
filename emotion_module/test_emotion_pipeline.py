
import json

from emotion_module.emotion_model import detect_emotions


# ==========================================
# TEST DATA
# ==========================================

test_cases = [

    {
        "name": "Slang only",
        "text": "Bro, I am cooked because my exam is tomorrow"
    },

    {
        "name": "Emoji only",
        "text": "I miss my family 😭💔"
    },

    {
        "name": "Slang and emojis",
        "text": "Bro, that exam cooked me 💀😭"
    },

    {
        "name": "Positive slang and emoji",
        "text": "That performance was fire, she ate ✨"
    },

    {
        "name": "Humorous slang and emoji",
        "text": "LMAO bro that meme is hilarious 😭💀"
    },

    {
        "name": "Normal text",
        "text": "I am feeling very happy today."
    }

]


# ==========================================
# RUN EMOTION DETECTION
# ==========================================

for index, test in enumerate(test_cases, start=1):

    print("\n" + "=" * 70)

    print(f"TEST {index}: {test['name']}")

    print("=" * 70)

    print("\nOriginal text:")
    print(test["text"])

    # Run complete emotion pipeline
    result = detect_emotions(test["text"])

    # Display all experiments
    for experiment, data in result["experiments"].items():

        print("\n-----------------------------------")

        print(experiment)

        print("-----------------------------------")

        print("\nText given to classifier:")
        print(data["input_text"])

        print("\nPredicted emotions:")

        for prediction in data["predictions"]:

            print(
                f"{prediction['label']}: "
                f"{prediction['score']}"
            )

        if "context_phrases" in data:

            print("\nContext phrases:")
            print(data["context_phrases"])


print("\n" + "=" * 70)

print("ALL TESTS COMPLETED SUCCESSFULLY")

print("=" * 70)

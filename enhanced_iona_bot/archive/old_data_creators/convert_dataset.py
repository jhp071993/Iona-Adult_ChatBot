import json
from datasets import load_dataset

# Load the dataset
dataset = load_dataset("Maxx0/sexting-nsfw-adultconten")
split = dataset["train"]

# Format the dataset
formatted = []
for example in split:
    he = example.get("He")
    she = example.get("She")
    
    if isinstance(he, str) and isinstance(she, str):
        he = he.strip()
        she = she.strip()
        if he and she:
            formatted.append({"dialog": [he, she]})

# Save to file
with open("train_data.json", "w", encoding="utf-8") as f:
    json.dump(formatted, f, indent=2, ensure_ascii=False)

print(f"Saved {len(formatted)} dialogue pairs to train_data.json")

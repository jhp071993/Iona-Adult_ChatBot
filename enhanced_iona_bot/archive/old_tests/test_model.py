from transformers import AutoModelForCausalLM, AutoTokenizer
import torch

# Load your fine-tuned model from the correct directory
model = AutoModelForCausalLM.from_pretrained("fine_tuned_iona_v2/")
tokenizer = AutoTokenizer.from_pretrained("fine_tuned_iona_v2/")

# Start chatting
print("👋 Iona is ready! Type 'exit' to quit.")
while True:
    prompt = input("You: ")
    if prompt.lower() in ["exit", "quit", "bye"]:
        print("Iona: Goodbye!")
        break

    inputs = tokenizer(prompt, return_tensors="pt")

    output = model.generate(
        **inputs,
        max_new_tokens=60,
        temperature=0.8,
        top_p=0.9,
        do_sample=True,
        pad_token_id=tokenizer.eos_token_id
    )

    response = tokenizer.decode(output[0], skip_special_tokens=True)
    print("Iona:", response)
Q
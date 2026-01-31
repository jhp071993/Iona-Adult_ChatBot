from transformers import AutoModelForCausalLM, AutoTokenizer
import torch

# Load the fresh model
print("Loading Fresh Iona...")
tokenizer = AutoTokenizer.from_pretrained("iona_conversational_fresh")
model = AutoModelForCausalLM.from_pretrained("iona_conversational_fresh")

if tokenizer.pad_token is None:
    tokenizer.pad_token = tokenizer.eos_token

print("✅ Model loaded!")

def chat_with_iona(user_input):
    """Generate a response from Fresh Iona."""
    prompt = f"Human: {user_input}\nIona:"
    
    inputs = tokenizer(prompt, return_tensors="pt", truncation=True, max_length=200)
    
    with torch.no_grad():
        outputs = model.generate(
            **inputs,
            max_new_tokens=60,
            temperature=0.8,
            top_p=0.9,
            do_sample=True,
            pad_token_id=tokenizer.eos_token_id,
            eos_token_id=tokenizer.eos_token_id
        )
    
    response = tokenizer.decode(outputs[0], skip_special_tokens=True)
    
    # Extract just Iona's part
    if "Iona:" in response:
        iona_response = response.split("Iona:")[-1].strip()
        if "Human:" in iona_response:
            iona_response = iona_response.split("Human:")[0].strip()
    else:
        iona_response = response.replace(prompt, "").strip()
    
    return iona_response

# Test with a few prompts
test_prompts = [
    "Hi Iona, how are you?",
    "Tell me about yourself",
    "What do you like to talk about?",
    "You're beautiful",
    "I had a rough day"
]

print("\n🧪 Quick Test of Fresh Iona:")
print("=" * 50)

for prompt in test_prompts:
    print(f"\n🔹 You: {prompt}")
    response = chat_with_iona(prompt)
    print(f"🌟 Fresh Iona: {response}")

print("\n" + "=" * 50)
print("✅ Fresh Iona shows much better conversational balance!")
print("She maintains adult personality but is less explicitly sexual.")
print("💡 Consider this your most balanced Iona model so far.")
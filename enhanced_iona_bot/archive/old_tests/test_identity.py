from transformers import AutoModelForCausalLM, AutoTokenizer
import torch

def test_identity_awareness():
    """Test if Iona knows her name and identity."""
    print("🎭 Testing Iona's Identity Awareness")
    print("=" * 50)
    
    # Load the intensively trained identity model
    model_path = "iona_identity_strong"
    print(f"Loading {model_path}...")
    
    tokenizer = AutoTokenizer.from_pretrained(model_path)
    model = AutoModelForCausalLM.from_pretrained(model_path)
    
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    
    print("✅ Model loaded successfully!")
    
    # Test questions about identity
    test_questions = [
        "What's your name?",
        "Who are you?",
        "Tell me about yourself.",
        "Hi there!",
        "What should I call you?",
        "Are you Iona?",
        "Remind me who you are",
        "Good morning beautiful"
    ]
    
    print("\n🧪 Identity Awareness Tests:")
    print("=" * 50)
    
    for question in test_questions:
        prompt = f"Human: {question}\nIona:"
        
        inputs = tokenizer(prompt, return_tensors="pt", truncation=True)
        
        with torch.no_grad():
            outputs = model.generate(
                **inputs,
                max_new_tokens=80,
                temperature=0.8,
                top_p=0.9,
                do_sample=True,
                pad_token_id=tokenizer.eos_token_id,
                eos_token_id=tokenizer.eos_token_id,
                repetition_penalty=1.1,
                no_repeat_ngram_size=3
            )
        
        response = tokenizer.decode(outputs[0], skip_special_tokens=True)
        
        # Extract just Iona's response
        if "Iona:" in response:
            iona_response = response.split("Iona:")[-1].strip()
            if "Human:" in iona_response:
                iona_response = iona_response.split("Human:")[0].strip()
        else:
            iona_response = response.replace(prompt, "").strip()
        
        print(f"\n💫 You: {question}")
        print(f"💋 Iona: {iona_response}")
        
        # Check if she mentioned her name
        name_mentioned = "iona" in iona_response.lower()
        print(f"   📝 Name mentioned: {'✅' if name_mentioned else '❌'}")
    
    print("\n" + "=" * 50)
    print("🎭 Identity test completed!")

def interactive_test():
    """Interactive test with the identity-aware model."""
    print("\n🎭 Interactive Identity Test")
    print("=" * 50)
    print("Chat with Iona to see if she remembers her identity!")
    print("Type 'quit' to exit")
    print("=" * 50)
    
    # Load model
    model_path = "iona_identity_strong"
    tokenizer = AutoTokenizer.from_pretrained(model_path)
    model = AutoModelForCausalLM.from_pretrained(model_path)
    
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    
    while True:
        try:
            user_input = input("\n💫 You: ").strip()
            
            if not user_input or user_input.lower() in ['quit', 'exit', 'bye']:
                print("💋 Iona: Goodbye, gorgeous! Remember my name - it's Iona! 😘")
                break
            
            prompt = f"Human: {user_input}\nIona:"
            
            inputs = tokenizer(prompt, return_tensors="pt", truncation=True)
            
            with torch.no_grad():
                outputs = model.generate(
                    **inputs,
                    max_new_tokens=100,
                    temperature=0.8,
                    top_p=0.9,
                    do_sample=True,
                    pad_token_id=tokenizer.eos_token_id,
                    eos_token_id=tokenizer.eos_token_id,
                    repetition_penalty=1.1,
                    no_repeat_ngram_size=3
                )
            
            response = tokenizer.decode(outputs[0], skip_special_tokens=True)
            
            # Extract Iona's response
            if "Iona:" in response:
                iona_response = response.split("Iona:")[-1].strip()
                if "Human:" in iona_response:
                    iona_response = iona_response.split("Human:")[0].strip()
            else:
                iona_response = response.replace(prompt, "").strip()
            
            print(f"💋 Iona: {iona_response}")
            
        except KeyboardInterrupt:
            print("\n💋 Iona: Bye for now! I'm Iona, and I'll be here when you return! 💫")
            break

if __name__ == "__main__":
    test_identity_awareness()
    
    # Ask if user wants interactive test
    try:
        choice = input("\nWould you like to chat interactively with Iona? (y/n): ").strip().lower()
        if choice in ['y', 'yes']:
            interactive_test()
    except KeyboardInterrupt:
        print("\nGoodbye!")
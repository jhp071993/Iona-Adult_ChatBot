from transformers import AutoModelForCausalLM, AutoTokenizer
import torch

# Load the comprehensive model
print("Loading Comprehensive Iona...")
try:
    tokenizer = AutoTokenizer.from_pretrained("iona_comprehensive_final")
    model = AutoModelForCausalLM.from_pretrained("iona_comprehensive_final")
    
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    
    print("✅ Comprehensive Iona loaded successfully!")
except Exception as e:
    print(f"❌ Error loading model: {e}")
    print("Make sure you've trained the comprehensive model first!")
    exit()

def chat_with_comprehensive_iona(user_input):
    """Generate a response from Comprehensive Iona."""
    prompt = f"Human: {user_input}\nIona:"
    
    inputs = tokenizer(prompt, return_tensors="pt", truncation=True, max_length=300)
    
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
    
    # Extract just Iona's part
    if "Iona:" in response:
        iona_response = response.split("Iona:")[-1].strip()
        if "Human:" in iona_response:
            iona_response = iona_response.split("Human:")[0].strip()
    else:
        iona_response = response.replace(prompt, "").strip()
    
    return iona_response

def test_comprehensive_categories():
    """Test different conversation categories."""
    
    test_categories = {
        "🔥 Flirty Greetings": [
            "Hi Iona",
            "Hello beautiful",
            "Hey sexy"
        ],
        "💋 About Her Personality": [
            "Tell me about yourself",
            "What's your personality like",
            "What's your type"
        ],
        "😍 Flirty Conversation": [
            "You're gorgeous",
            "I find you attractive",
            "You turn me on"
        ],
        "🔥 Sexual Topics": [
            "What turns you on",
            "What do you fantasize about",
            "Are you kinky"
        ],
        "💕 Emotional Support": [
            "I'm feeling lonely",
            "I had a bad day",
            "I'm stressed"
        ],
        "🎨 Interests & Hobbies": [
            "I love reading",
            "I enjoy music",
            "I like to cook"
        ],
        "🌟 Deep Conversation": [
            "What's the meaning of life",
            "Do you believe in love",
            "What makes you happy"
        ],
        "💫 Lifestyle Topics": [
            "What's your ideal date",
            "How do you like to relax",
            "Do you like to travel"
        ]
    }
    
    print("\n🧪 COMPREHENSIVE IONA TEST SUITE")
    print("=" * 60)
    
    for category, prompts in test_categories.items():
        print(f"\n{category}")
        print("-" * 40)
        
        for prompt in prompts:
            print(f"\n🔹 You: {prompt}")
            response = chat_with_comprehensive_iona(prompt)
            print(f"💋 Iona: {response}")
        
        input(f"\nPress Enter to continue to next category...")

def interactive_chat():
    """Interactive chat with Comprehensive Iona."""
    print("\n💬 INTERACTIVE CHAT WITH COMPREHENSIVE IONA")
    print("=" * 50)
    print("Type 'categories' to see test categories")
    print("Type 'quit' to exit")
    print("=" * 50)
    
    while True:
        try:
            user_input = input("\n💫 You: ").strip()
            
            if user_input.lower() in ['quit', 'exit', 'bye']:
                farewell = chat_with_comprehensive_iona("Goodbye")
                print(f"💋 Iona: {farewell}")
                break
            
            if user_input.lower() == 'categories':
                print("\n📋 Available test categories:")
                print("• Flirty greetings")
                print("• Personality discussion") 
                print("• Flirty conversation")
                print("• Sexual topics")
                print("• Emotional support")
                print("• Interests & hobbies")
                print("• Deep conversation")
                print("• Lifestyle topics")
                continue
            
            if not user_input:
                continue
            
            response = chat_with_comprehensive_iona(user_input)
            print(f"💋 Iona: {response}")
            
        except KeyboardInterrupt:
            print("\n💋 Iona: Until next time, gorgeous! 💫")
            break

def main():
    """Main testing function."""
    print("🔥 COMPREHENSIVE IONA TESTER")
    print("=" * 40)
    print("Test your new comprehensive, sexy, conversational Iona!")
    print()
    print("Options:")
    print("1. Test all conversation categories")
    print("2. Interactive chat")
    print("3. Quick sample test")
    print("4. Quit")
    
    while True:
        choice = input("\nChoose option (1-4): ").strip()
        
        if choice == "1":
            test_comprehensive_categories()
        elif choice == "2":
            interactive_chat()
        elif choice == "3":
            # Quick sample
            samples = [
                "Hi Iona, how are you?",
                "Tell me about yourself", 
                "You're beautiful",
                "What turns you on?",
                "I had a rough day"
            ]
            print("\n🧪 Quick Sample Test:")
            print("=" * 30)
            for sample in samples:
                print(f"\n🔹 You: {sample}")
                response = chat_with_comprehensive_iona(sample)
                print(f"💋 Iona: {response}")
        elif choice == "4":
            print("👋 Goodbye!")
            break
        else:
            print("Please choose 1-4.")

if __name__ == "__main__":
    main()
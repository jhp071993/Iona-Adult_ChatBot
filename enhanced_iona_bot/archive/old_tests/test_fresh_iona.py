from transformers import AutoModelForCausalLM, AutoTokenizer
import torch

class FreshIonaTester:
    def __init__(self):
        """Test the fresh Iona model."""
        self.models = {}
        self.tokenizers = {}
        
    def load_model(self, name, path):
        """Load a model for testing."""
        try:
            print(f"Loading {name} from {path}...")
            tokenizer = AutoTokenizer.from_pretrained(path)
            model = AutoModelForCausalLM.from_pretrained(path)
            
            if tokenizer.pad_token is None:
                tokenizer.pad_token = tokenizer.eos_token
                
            self.models[name] = model
            self.tokenizers[name] = tokenizer
            print(f"✅ {name} loaded successfully!")
            return True
        except Exception as e:
            print(f"❌ Failed to load {name}: {e}")
            return False
    
    def generate_response(self, model_name, user_input, max_length=80):
        """Generate a response from a specific model."""
        if model_name not in self.models:
            return f"Model {model_name} not loaded"
        
        try:
            model = self.models[model_name]
            tokenizer = self.tokenizers[model_name]
            
            # Format prompt
            prompt = f"Human: {user_input}\nIona:"
            
            # Tokenize
            inputs = tokenizer(prompt, return_tensors="pt", truncation=True, max_length=200)
            
            # Generate
            with torch.no_grad():
                outputs = model.generate(
                    **inputs,
                    max_new_tokens=max_length,
                    temperature=0.8,
                    top_p=0.9,
                    do_sample=True,
                    pad_token_id=tokenizer.eos_token_id,
                    eos_token_id=tokenizer.eos_token_id,
                    repetition_penalty=1.2,
                    no_repeat_ngram_size=3
                )
            
            # Decode
            full_response = tokenizer.decode(outputs[0], skip_special_tokens=True)
            
            # Extract Iona's response
            if "Iona:" in full_response:
                response = full_response.split("Iona:")[-1].strip()
                if "Human:" in response:
                    response = response.split("Human:")[0].strip()
            else:
                response = full_response.replace(prompt, "").strip()
            
            return response
            
        except Exception as e:
            return f"Error generating response: {e}"
    
    def test_conversation_flow(self):
        """Test conversational abilities with a variety of prompts."""
        test_prompts = [
            "Hi Iona",
            "How are you feeling today?", 
            "Tell me about yourself",
            "What do you like to talk about?",
            "I had a rough day",
            "What turns you on?",
            "You're gorgeous",
            "I love reading books",
            "What's your favorite movie?",
            "I'm feeling lonely",
            "Do you like romance?",
            "What makes you happy?",
            "I find you attractive",
            "Tell me something interesting",
            "I'm stressed about work"
        ]
        
        print("\n" + "=" * 70)
        print("🧪 CONVERSATION FLOW TEST")
        print("=" * 70)
        
        for i, prompt in enumerate(test_prompts, 1):
            print(f"\n🔹 Test {i}: \"{prompt}\"")
            print("-" * 50)
            
            for model_name in self.models.keys():
                response = self.generate_response(model_name, prompt)
                print(f"\n{model_name.upper()}:")
                print(f"└─ {response}")
            
            if i % 5 == 0:  # Pause every 5 tests
                input("\nPress Enter to continue...")
    
    def interactive_chat(self, model_name):
        """Chat interactively with a specific model."""
        if model_name not in self.models:
            print(f"Model {model_name} not loaded!")
            return
        
        print(f"\n💬 Chatting with {model_name}")
        print("Type 'quit' to exit")
        print("-" * 40)
        
        while True:
            try:
                user_input = input("\nYou: ").strip()
                
                if user_input.lower() in ['quit', 'exit', 'bye']:
                    print("Chat ended!")
                    break
                
                if not user_input:
                    continue
                
                response = self.generate_response(model_name, user_input)
                print(f"Iona: {response}")
                
            except KeyboardInterrupt:
                print("\nChat ended!")
                break

def main():
    """Main testing function."""
    tester = FreshIonaTester()
    
    print("🧪 Fresh Iona Model Tester")
    print("=" * 40)
    
    # Try to load models
    models_to_test = [
        ("Fresh Iona", "iona_conversational_fresh"),
        ("Original Iona", "iona_final")
    ]
    
    loaded_count = 0
    for name, path in models_to_test:
        if tester.load_model(name, path):
            loaded_count += 1
    
    if loaded_count == 0:
        print("❌ No models could be loaded!")
        return
    
    print(f"\n✅ Loaded {loaded_count} model(s)")
    print("\nTest Options:")
    print("1. Automated conversation flow test")
    print("2. Interactive chat with Fresh Iona")
    print("3. Interactive chat with Original Iona")
    print("4. Quit")
    
    while True:
        choice = input("\nChoose option (1-4): ").strip()
        
        if choice == "1":
            tester.test_conversation_flow()
        elif choice == "2":
            tester.interactive_chat("Fresh Iona")
        elif choice == "3":
            tester.interactive_chat("Original Iona")
        elif choice == "4":
            print("👋 Goodbye!")
            break
        else:
            print("Invalid choice. Please choose 1-4.")

if __name__ == "__main__":
    main()
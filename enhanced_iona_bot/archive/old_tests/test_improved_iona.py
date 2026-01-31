from transformers import AutoModelForCausalLM, AutoTokenizer
import torch

class ModelTester:
    def __init__(self):
        """Initialize the model tester."""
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
    
    def generate_response(self, model_name, user_input, max_length=100):
        """Generate a response from a specific model."""
        if model_name not in self.models:
            return f"Model {model_name} not loaded"
        
        try:
            model = self.models[model_name]
            tokenizer = self.tokenizers[model_name]
            
            # Format prompt
            prompt = f"Human: {user_input}\nIona:"
            
            # Tokenize
            inputs = tokenizer(prompt, return_tensors="pt", truncation=True, max_length=400)
            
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
                    repetition_penalty=1.1,
                    no_repeat_ngram_size=2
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
    
    def compare_models(self, test_questions):
        """Compare responses from all loaded models."""
        if not self.models:
            print("❌ No models loaded!")
            return
        
        print("\n" + "=" * 80)
        print("🔍 MODEL COMPARISON")
        print("=" * 80)
        
        for i, question in enumerate(test_questions, 1):
            print(f"\n🔹 Test {i}: \"{question}\"")
            print("-" * 60)
            
            for model_name in self.models.keys():
                response = self.generate_response(model_name, question)
                print(f"\n{model_name.upper()}:")
                print(f"└─ {response}")
            
            print("-" * 60)
    
    def interactive_test(self):
        """Interactive testing mode."""
        if not self.models:
            print("❌ No models loaded!")
            return
        
        print("\n" + "=" * 60)
        print("🎮 INTERACTIVE MODEL TESTING")
        print("=" * 60)
        print("Available models:", ", ".join(self.models.keys()))
        print("Commands: 'compare [question]', 'quit', or just type a question")
        print("=" * 60)
        
        while True:
            try:
                user_input = input("\n💬 Your question: ").strip()
                
                if user_input.lower() in ['quit', 'exit', 'bye']:
                    print("👋 Goodbye!")
                    break
                
                if not user_input:
                    continue
                
                if user_input.startswith('compare '):
                    question = user_input[8:].strip()
                    self.compare_models([question])
                else:
                    # Show responses from all models
                    print(f"\n🔹 Question: \"{user_input}\"")
                    print("-" * 50)
                    
                    for model_name in self.models.keys():
                        response = self.generate_response(model_name, user_input)
                        print(f"\n{model_name.upper()}:")
                        print(f"└─ {response}")
                
            except KeyboardInterrupt:
                print("\n👋 Goodbye!")
                break

def main():
    """Main testing function."""
    tester = ModelTester()
    
    print("🧪 Iona Model Comparison Tool")
    print("=" * 50)
    
    # Try to load available models
    models_to_test = [
        ("Original Iona", "iona_final"),
        ("Improved Iona", "improved_iona_conversational")
    ]
    
    loaded_models = 0
    for name, path in models_to_test:
        if tester.load_model(name, path):
            loaded_models += 1
    
    if loaded_models == 0:
        print("❌ No models could be loaded!")
        return
    
    # Predefined test questions
    test_questions = [
        "Hello, how are you?",
        "What's your name?",
        "Tell me about yourself",
        "I'm feeling sad today",
        "What do you think about art?",
        "I love reading books",
        "What makes you happy?",
        "Tell me something interesting",
        "I'm stressed about work",
        "What's your favorite color?"
    ]
    
    print(f"\n✅ Loaded {loaded_models} model(s)")
    print("\nOptions:")
    print("1. Run predefined comparison tests")
    print("2. Interactive testing mode")
    print("3. Quit")
    
    choice = input("\nChoose option (1-3): ").strip()
    
    if choice == "1":
        tester.compare_models(test_questions)
    elif choice == "2":
        tester.interactive_test()
    else:
        print("👋 Goodbye!")

if __name__ == "__main__":
    main()
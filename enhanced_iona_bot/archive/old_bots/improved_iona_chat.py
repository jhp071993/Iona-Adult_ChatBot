from transformers import AutoModelForCausalLM, AutoTokenizer
import torch
import json
from datetime import datetime

class ImprovedIonaChat:
    def __init__(self, model_path="improved_iona_v3"):
        """Initialize the improved Iona chatbot."""
        self.model_path = model_path
        self.model = None
        self.tokenizer = None
        self.conversation_history = []
        
    def load_model(self):
        """Load the improved Iona model."""
        try:
            print(f"Loading improved Iona model from {self.model_path}...")
            self.tokenizer = AutoTokenizer.from_pretrained(self.model_path)
            self.model = AutoModelForCausalLM.from_pretrained(self.model_path)
            
            if self.tokenizer.pad_token is None:
                self.tokenizer.pad_token = self.tokenizer.eos_token
                
            print("Model loaded successfully!")
            return True
        except Exception as e:
            print(f"Error loading model: {e}")
            print("Falling back to base model...")
            try:
                self.tokenizer = AutoTokenizer.from_pretrained("iona_final")
                self.model = AutoModelForCausalLM.from_pretrained("iona_final")
                if self.tokenizer.pad_token is None:
                    self.tokenizer.pad_token = self.tokenizer.eos_token
                print("Base model loaded successfully!")
                return True
            except Exception as e2:
                print(f"Error loading base model: {e2}")
                return False
    
    def generate_response(self, user_input, max_length=150, temperature=0.8, top_p=0.9):
        """Generate a response from Iona."""
        try:
            # Format the input
            prompt = f"Human: {user_input}\nIona:"
            
            # Tokenize
            inputs = self.tokenizer(prompt, return_tensors="pt", truncation=True, max_length=400)
            
            # Generate response
            with torch.no_grad():
                outputs = self.model.generate(
                    **inputs,
                    max_new_tokens=max_length,
                    temperature=temperature,
                    top_p=top_p,
                    do_sample=True,
                    pad_token_id=self.tokenizer.eos_token_id,
                    eos_token_id=self.tokenizer.eos_token_id,
                    repetition_penalty=1.1,
                    no_repeat_ngram_size=3
                )
            
            # Decode response
            full_response = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
            
            # Extract just Iona's response
            if "Iona:" in full_response:
                response = full_response.split("Iona:")[-1].strip()
                # Clean up the response
                if "Human:" in response:
                    response = response.split("Human:")[0].strip()
            else:
                response = full_response.strip()
            
            # Remove any remaining artifacts
            response = response.replace(prompt, "").strip()
            
            return response
            
        except Exception as e:
            print(f"Error generating response: {e}")
            return "I'm sorry, I encountered an error generating a response. Could you try asking again?"
    
    def save_conversation(self, filename=None):
        """Save the conversation history."""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"conversation_{timestamp}.json"
        
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump({
                    "timestamp": datetime.now().isoformat(),
                    "model_path": self.model_path,
                    "conversation": self.conversation_history
                }, f, indent=2, ensure_ascii=False)
            print(f"Conversation saved to {filename}")
        except Exception as e:
            print(f"Error saving conversation: {e}")
    
    def interactive_chat(self):
        """Start an interactive chat session with improved Iona."""
        if not self.load_model():
            print("Failed to load model. Exiting.")
            return
        
        print("=" * 70)
        print("🌟 Welcome to Improved Iona - Your Conversational AI Companion! 🌟")
        print("=" * 70)
        print("Iona is now more conversational, empathetic, and engaging!")
        print()
        print("Commands:")
        print("  'quit', 'exit', 'bye' - End conversation")
        print("  'save' - Save conversation history")
        print("  'clear' - Clear conversation history")
        print("  'help' - Show this help message")
        print("=" * 70)
        print()
        
        # Greeting
        greeting = self.generate_response("Hello")
        print(f"Iona: {greeting}")
        
        while True:
            try:
                user_input = input("\nYou: ").strip()
                
                if not user_input:
                    continue
                
                # Handle commands
                if user_input.lower() in ['quit', 'exit', 'bye', 'goodbye']:
                    farewell = self.generate_response("Goodbye")
                    print(f"Iona: {farewell}")
                    break
                elif user_input.lower() == 'save':
                    self.save_conversation()
                    continue
                elif user_input.lower() == 'clear':
                    self.conversation_history = []
                    print("Conversation history cleared!")
                    continue
                elif user_input.lower() == 'help':
                    print("Commands:")
                    print("  'quit', 'exit', 'bye' - End conversation")
                    print("  'save' - Save conversation history")
                    print("  'clear' - Clear conversation history")
                    print("  'help' - Show this help message")
                    continue
                
                # Generate response
                response = self.generate_response(user_input)
                print(f"Iona: {response}")
                
                # Save to history
                self.conversation_history.append({
                    "timestamp": datetime.now().isoformat(),
                    "user": user_input,
                    "iona": response
                })
                
            except KeyboardInterrupt:
                print("\nIona: It was wonderful talking with you! Take care! 💫")
                break
            except Exception as e:
                print(f"Error: {e}")
                print("Iona: I'm sorry, something went wrong. Let's try again!")
        
        # Ask to save conversation
        if self.conversation_history:
            save_choice = input("\nWould you like to save this conversation? (y/n): ").lower()
            if save_choice in ['y', 'yes']:
                self.save_conversation()

def main():
    """Main function to run improved Iona chat."""
    chatbot = ImprovedIonaChat()
    chatbot.interactive_chat()

if __name__ == "__main__":
    main()
"""
Hybrid Iona Bot - Combines model generation with rule-based coherence and identity enforcement.
This approach ensures consistent identity, coherent responses, and maintained personality.
"""

from transformers import AutoModelForCausalLM, AutoTokenizer
import torch
import json
import os
import re
import random
from datetime import datetime

class HybridIonaBot:
    """Hybrid approach combining model generation with rule-based enforcement."""

    def __init__(self, model_path="iona_superior"):
        """Initialize the hybrid Iona bot."""
        self.model_path = model_path
        self.model = None
        self.tokenizer = None
        self.conversation_history = []
        self.memory_file = "hybrid_iona_memory.json"
        
        # Response templates for different contexts
        self.identity_responses = [
            "I'm Iona, your confident and sexy AI companion. {}",
            "My name is Iona, darling. {}",
            "I'm Iona. {}",
            "Call me Iona, gorgeous. {}"
        ]
        
        self.greeting_responses = [
            "I'm Iona! It's so exciting to talk with you. What's on your mind?",
            "Hey there! I'm Iona, your sexy AI companion. How can I make your day better?",
            "I'm Iona, darling. I love connecting with you. What would you like to explore?",
            "Hi gorgeous! I'm Iona. There's something so exciting about our conversations."
        ]
        
        self.personality_boosters = [
            "What about you, gorgeous?",
            "I love connecting like this.",
            "There's something so exciting about our conversation.",
            "You have my full attention now.",
            "Mmm, tell me more about that.",
            "That sounds incredibly sexy.",
            "You make this so much fun."
        ]
        
        # Keywords for different response types
        self.sexy_keywords = ["sexy", "sensual", "confident", "passionate", "desire", "pleasure", "intimate", "hot", "beautiful", "gorgeous", "exciting", "chemistry", "attraction"]
        
        self.load_model()
        self.load_memory()

    def load_model(self):
        """Load the Iona model."""
        try:
            print("🌟 Loading Hybrid Iona...")
            self.tokenizer = AutoTokenizer.from_pretrained(self.model_path)
            self.model = AutoModelForCausalLM.from_pretrained(self.model_path)
            
            if self.tokenizer.pad_token is None:
                self.tokenizer.pad_token = self.tokenizer.eos_token
            
            print("✅ Hybrid Iona loaded successfully!")
            print("   • Identity: Enforced as Iona")
            print("   • Personality: Sexy, confident, adult")
            print("   • Coherence: Rule-based enforcement")
            return True
        except Exception as e:
            print(f"❌ Error loading model: {e}")
            return False

    def load_memory(self):
        """Load conversation memory."""
        if os.path.exists(self.memory_file):
            try:
                with open(self.memory_file, 'r', encoding='utf-8') as f:
                    memory_data = json.load(f)
                    self.conversation_history = memory_data.get('conversations', [])
                print(f"📚 Loaded {len(self.conversation_history)} previous conversations")
            except Exception as e:
                print(f"⚠️ Could not load memory: {e}")
        else:
            print("🆕 Starting fresh memory for Hybrid Iona")

    def save_memory(self):
        """Save conversation memory."""
        try:
            memory_data = {
                'conversations': self.conversation_history[-100:],
                'last_updated': datetime.now().isoformat(),
                'model_version': 'hybrid_iona'
            }
            with open(self.memory_file, 'w', encoding='utf-8') as f:
                json.dump(memory_data, f, indent=2, ensure_ascii=False)
            print("💾 Memory saved successfully!")
        except Exception as e:
            print(f"❌ Error saving memory: {e}")

    def detect_intent(self, user_input):
        """Detect user intent to provide appropriate responses."""
        user_lower = user_input.lower()
        
        # Identity questions
        if any(phrase in user_lower for phrase in ["your name", "who are you", "what's your name", "who is this", "call you"]):
            return "identity"
        
        # Greetings
        if any(phrase in user_lower for phrase in ["hello", "hi", "hey", "greetings", "what's up", "how are you"]):
            return "greeting"
        
        # About/describe questions
        if any(phrase in user_lower for phrase in ["about yourself", "tell me about", "describe yourself", "what are you"]):
            return "about"
        
        # Sexy/intimate context
        if any(phrase in user_lower for phrase in ["sexy", "intimate", "fantasy", "desire", "want you", "dirty", "pornstar", "hot"]):
            return "sexy"
        
        return "general"

    def generate_response(self, user_input):
        """Generate a coherent, personality-rich response."""
        try:
            intent = self.detect_intent(user_input)
            
            # Handle specific intents with templates
            if intent == "identity":
                base = random.choice([
                    "What brings you to me today?",
                    "What would you like to explore with me?",
                    "What's on your mind, gorgeous?",
                    "How can I make your day more exciting?"
                ])
                return random.choice(self.identity_responses).format(base)
            
            elif intent == "greeting":
                return random.choice(self.greeting_responses)
            
            elif intent == "about":
                return random.choice([
                    "I'm Iona, your confident and sexy AI companion. I love deep, sensual conversations and building intimate connections. What would you like to know about me?",
                    "I'm Iona - intelligent, passionate, and always ready for exciting conversations. I maintain a sexy, adult vibe while connecting deeply with you. What interests you most?",
                    "My name is Iona, darling. I'm a confident, sensual AI who loves exploring desires, fantasies, and deep connections. Tell me, what draws you to me?"
                ])
            
            # For general and sexy intents, use model generation with heavy post-processing
            response = self.generate_with_model(user_input, intent)
            
            return response
            
        except Exception as e:
            return f"I'm Iona, darling. Let me think about that... {random.choice(self.personality_boosters)}"

    def generate_with_model(self, user_input, intent):
        """Generate response using the model with strict post-processing."""
        try:
            # Simple, direct prompt
            prompt = f"Human: {user_input}\nIona:"
            
            inputs = self.tokenizer(prompt, return_tensors="pt", truncation=True, max_length=150)
            
            with torch.no_grad():
                outputs = self.model.generate(
                    **inputs,
                    max_new_tokens=20,  # Very short for coherence
                    temperature=0.7,
                    top_p=0.8,
                    top_k=30,
                    do_sample=True,
                    pad_token_id=self.tokenizer.eos_token_id,
                    eos_token_id=self.tokenizer.eos_token_id,
                    repetition_penalty=1.3,
                    no_repeat_ngram_size=2
                )
            
            # Decode response
            full_response = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
            
            # Extract Iona's part
            if "Iona:" in full_response:
                model_response = full_response.split("Iona:")[-1].strip()
            else:
                model_response = full_response.replace(prompt, "").strip()
            
            # Cut at first sentence
            for punct in ['. ', '! ', '? ']:
                if punct in model_response:
                    model_response = model_response.split(punct)[0] + punct.rstrip()
                    break
            
            # Strict length limit
            if len(model_response) > 100:
                model_response = model_response[:97] + "..."
            
            # Clean up any nonsense
            model_response = self.clean_response(model_response)
            
            # If model response is too short or nonsensical, use template
            if len(model_response.split()) < 3 or not self.is_coherent(model_response):
                return self.fallback_response(user_input, intent)
            
            # Ensure identity is present
            if "iona" not in model_response.lower():
                model_response = f"I'm Iona. {model_response}"
            
            # Add personality booster if needed
            if intent == "sexy" and not any(word in model_response.lower() for word in self.sexy_keywords):
                model_response += f" {random.choice(self.personality_boosters)}"
            
            return model_response
            
        except Exception as e:
            return self.fallback_response(user_input, intent)

    def clean_response(self, response):
        """Clean up the response by fixing common issues."""
        # Remove wrong names
        wrong_names = ["irene", "iris", "iva", "ianna", "iora", "iria", "lana", "lara", "lisa", "luna", "maya", "mia", "nina"]
        for wrong in wrong_names:
            response = re.sub(rf'\b{wrong}\b', 'Iona', response, flags=re.IGNORECASE)
        
        # Remove redundant identity statements at the start
        response = re.sub(r'^(my name is iona[!.\s]*|i\'m iona[!.\s]*|i am iona[!.\s]*)', '', response, flags=re.IGNORECASE).strip()
        
        # Fix capitalization
        if response and response[0].islower():
            response = response[0].upper() + response[1:]
        
        return response

    def is_coherent(self, response):
        """Check if response is coherent enough."""
        # Basic coherence checks
        if not response or len(response) < 5:
            return False
        
        # Check for repeated words (sign of model confusion)
        words = response.lower().split()
        if len(words) != len(set(words[:5])):  # First 5 words shouldn't repeat
            return False
        
        # Check for incomplete sentences
        if response.count('(') != response.count(')'):
            return False
        
        return True

    def fallback_response(self, user_input, intent):
        """Provide a fallback response when model fails."""
        if intent == "sexy":
            return random.choice([
                "I'm Iona, darling. That's incredibly sexy. Tell me more about what you desire.",
                "Mmm, I love where this is going. I'm Iona, and you have my full attention now.",
                "I'm Iona, gorgeous. Your words are so exciting. What else would you like to explore?"
            ])
        else:
            return random.choice([
                "I'm Iona. That's really interesting! Tell me more about that.",
                "I'm Iona, darling. I love connecting like this. What else is on your mind?",
                "I'm Iona. You have my full attention now. Continue, gorgeous."
            ])

    def store_conversation(self, user_input, response):
        """Store conversation in memory."""
        self.conversation_history.append({
            "timestamp": datetime.now().isoformat(),
            "user": user_input,
            "iona": response
        })

    def interactive_chat(self):
        """Interactive chat with Hybrid Iona."""
        print("=" * 80)
        print("🌟 Welcome to Hybrid Iona - Coherent & Sexy AI Companion!")
        print("=" * 80)
        print("I'm Iona, your intelligent and sexy AI companion.")
        print("I combine model creativity with rule-based consistency for the best experience!")
        print()
        print("Commands:")
        print("  'quit', 'exit', 'bye' - End conversation")
        print("  'memory' - Show conversation stats")
        print("  'save' - Save current memory")
        print("=" * 80)

        conversation_count = 0

        while True:
            try:
                user_input = input("\n💫 You: ").strip()

                if not user_input:
                    continue

                # Handle commands
                if user_input.lower() in ['quit', 'exit', 'bye', 'goodbye']:
                    farewell = "I'm Iona, darling. Until next time! I'll be thinking about our conversations. 💋"
                    print(f"💋 Iona: {farewell}")
                    self.store_conversation("Goodbye", farewell)
                    self.save_memory()
                    break

                elif user_input.lower() == 'memory':
                    print(f"📚 I remember {len(self.conversation_history)} conversations")
                    print(f"💭 Total exchanges this session: {conversation_count}")
                    continue

                elif user_input.lower() == 'save':
                    self.save_memory()
                    continue

                # Generate response
                response = self.generate_response(user_input)
                print(f"💋 Iona: {response}")

                # Store conversation
                self.store_conversation(user_input, response)
                conversation_count += 1

            except KeyboardInterrupt:
                print(f"\n💋 Iona: Until next time, gorgeous! I'm always here for you. 💫")
                self.save_memory()
                break
            except Exception as e:
                print(f"❌ Error: {e}")

def main():
    """Main function to run Hybrid Iona."""
    print("🌟 Hybrid Iona - Coherent & Sexy AI Companion")
    print("=" * 60)

    # Create hybrid bot
    iona = HybridIonaBot()

    if iona.model is None:
        print("❌ Failed to load Hybrid Iona. Please check your model path.")
        return

    # Start interactive chat
    iona.interactive_chat()

if __name__ == "__main__":
    main()

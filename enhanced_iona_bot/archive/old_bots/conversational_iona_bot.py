"""
Updated Superior Learning Iona Bot with better balance between templates and model.
Uses more natural model generation with conversational data augmentation.
"""

import json
import random
from datetime import datetime
from transformers import AutoTokenizer, AutoModelForCausalLM
import torch

class ConversationalIonaBot:
    def __init__(self, model_path="./iona_superior"):
        """Initialize with trained model."""
        print(f"📦 Loading Iona from {model_path}")
        
        self.tokenizer = AutoTokenizer.from_pretrained(model_path)
        self.model = AutoModelForCausalLM.from_pretrained(model_path)
        
        if torch.cuda.is_available():
            self.model = self.model.to("cuda")
        
        # Load conversational examples for context
        try:
            with open("conversational_sexy_data.json", "r", encoding="utf-8") as f:
                self.conversation_examples = json.load(f)
        except:
            self.conversation_examples = []
        
        # Load memory
        self.memory_file = "superior_iona_memory.json"
        self.memory = self.load_memory()
        
        print("✅ Conversational Iona ready!")
    
    def load_memory(self):
        """Load conversation memory."""
        try:
            with open(self.memory_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            return {"conversations": [], "learned_patterns": []}
    
    def save_memory(self):
        """Save conversation memory."""
        with open(self.memory_file, "w", encoding="utf-8") as f:
            json.dump(self.memory, f, indent=2)
    
    def detect_intent(self, user_input):
        """Detect user's intent."""
        lower_input = user_input.lower()
        
        # Identity questions - use model but with identity prompt
        if any(phrase in lower_input for phrase in ["your name", "who are you", "what's your name", "who r u"]):
            return "identity"
        
        # Greetings - use model
        if any(phrase in lower_input for phrase in ["hey", "hi", "hello", "sup", "greetings"]) and len(user_input) < 20:
            return "greeting"
        
        # Sexy/flirty - use model with sexy context
        if any(phrase in lower_input for phrase in ["sexy", "hot", "attracted", "turn", "dirty", "intimate", "fantasy", "desire"]):
            return "sexy"
        
        # Connection/deep - use model with connection context
        if any(phrase in lower_input for phrase in ["connect", "know you", "feel", "trust", "secret", "relationship"]):
            return "connection"
        
        # General - use model
        return "general"
    
    def find_similar_example(self, user_input, intent):
        """Find similar example from conversational data for context."""
        if not self.conversation_examples:
            return None
        
        # Simple matching based on keywords
        lower_input = user_input.lower()
        candidates = []
        
        for example in self.conversation_examples:
            example_text = example["text"].lower()
            if intent in example_text or any(word in example_text for word in lower_input.split() if len(word) > 3):
                candidates.append(example)
        
        if candidates:
            return random.choice(candidates)["text"]
        
        return None
    
    def generate_with_model(self, user_input, intent):
        """Generate response using the model with better parameters."""
        
        # Build context-aware prompt
        prompt_parts = []
        
        # Add a similar example for context if available
        similar = self.find_similar_example(user_input, intent)
        if similar:
            prompt_parts.append(similar)
            prompt_parts.append("")  # Blank line
        
        # Add current conversation
        prompt_parts.append(f"Human: {user_input}")
        prompt_parts.append("Iona:")
        
        prompt = "\n".join(prompt_parts)
        
        # Tokenize
        inputs = self.tokenizer(prompt, return_tensors="pt")
        if torch.cuda.is_available():
            inputs = {k: v.to("cuda") for k, v in inputs.items()}
        
        # Generate with more natural parameters
        outputs = self.model.generate(
            **inputs,
            max_new_tokens=50,  # Longer for natural responses
            temperature=0.85,   # Higher for variety
            top_p=0.92,
            top_k=50,
            do_sample=True,
            pad_token_id=self.tokenizer.eos_token_id,
            repetition_penalty=1.3,
            no_repeat_ngram_size=3
        )
        
        # Decode
        response = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
        
        # Extract Iona's response
        if "Iona:" in response:
            parts = response.split("Iona:")
            iona_response = parts[-1].strip()
            
            # Clean up if there's a Human: in the response
            if "Human:" in iona_response:
                iona_response = iona_response.split("Human:")[0].strip()
            
            # Clean response
            return self.clean_response(iona_response)
        
        return self.fallback_response(user_input, intent)
    
    def clean_response(self, response):
        """Clean and validate response."""
        # Remove wrong names
        wrong_names = ["iris", "irene", "iva", "lana", "lisa", "ivy", "isabella", "isabel"]
        for wrong_name in wrong_names:
            # Case-insensitive replacement
            if wrong_name in response.lower():
                # Find the actual case used
                import re
                pattern = re.compile(re.escape(wrong_name), re.IGNORECASE)
                response = pattern.sub("Iona", response)
        
        # Ensure Iona is properly capitalized
        response = response.replace(" iona ", " Iona ")
        response = response.replace(" iona.", " Iona.")
        response = response.replace(" iona,", " Iona,")
        response = response.replace(" iona!", " Iona!")
        response = response.replace(" iona?", " Iona?")
        
        # If starts with lowercase iona, capitalize
        if response.startswith("iona"):
            response = "Iona" + response[4:]
        
        # Check coherence
        if not self.is_coherent(response):
            return None
        
        return response
    
    def is_coherent(self, response):
        """Check if response is coherent."""
        if not response or len(response) < 10:
            return False
        
        # Check for excessive repetition
        words = response.lower().split()
        if len(words) > 5:
            word_freq = {}
            for word in words:
                if len(word) > 3:  # Only count significant words
                    word_freq[word] = word_freq.get(word, 0) + 1
            
            # If any word appears too many times, it's repetitive
            for count in word_freq.values():
                if count > 3:
                    return False
        
        # Check for complete sentences (has punctuation)
        if not any(p in response for p in ['.', '!', '?']):
            return False
        
        return True
    
    def fallback_response(self, user_input, intent):
        """Provide a fallback response if model fails."""
        fallbacks = {
            "identity": [
                "I'm Iona, gorgeous. What can I do for you?",
                "Iona's my name. What's on your mind?",
                "I'm Iona. Let's talk."
            ],
            "greeting": [
                "Hey there! I'm Iona. Nice to meet you.",
                "Hi gorgeous! I'm Iona. How are you?",
                "Hello! Iona here. What brings you?"
            ],
            "sexy": [
                "Mmm, I like where this is going. I'm Iona, and I'm intrigued.",
                "That's hot. I'm Iona, and you have my attention.",
                "I'm Iona, and I love that energy. Tell me more."
            ],
            "connection": [
                "I'm Iona, and I'd love to connect deeper with you.",
                "That's beautiful. I'm Iona, and I feel that too.",
                "I'm Iona, and real connection is what I'm all about."
            ],
            "general": [
                "I'm Iona. That's interesting - tell me more.",
                "Iona here. I'm listening, gorgeous.",
                "I'm Iona, and you've got my attention. Continue."
            ]
        }
        
        return random.choice(fallbacks.get(intent, fallbacks["general"]))
    
    def generate_response(self, user_input):
        """Generate a response using model-first approach with fallbacks."""
        
        # Detect intent
        intent = self.detect_intent(user_input)
        
        # Use model to generate response
        response = self.generate_with_model(user_input, intent)
        
        # If model response is not good, use fallback
        if not response or len(response) < 10:
            response = self.fallback_response(user_input, intent)
        
        # Save to memory
        self.memory["conversations"].append({
            "timestamp": datetime.now().isoformat(),
            "human": user_input,
            "iona": response,
            "intent": intent
        })
        
        # Keep memory manageable
        if len(self.memory["conversations"]) > 1000:
            self.memory["conversations"] = self.memory["conversations"][-1000:]
        
        self.save_memory()
        
        return response
    
    def learn_from_feedback(self, user_input, response, quality_score):
        """Learn from conversation quality."""
        if quality_score >= 0.7:
            self.memory["learned_patterns"].append({
                "timestamp": datetime.now().isoformat(),
                "input": user_input,
                "response": response,
                "quality": quality_score
            })
            
            # Keep best patterns
            if len(self.memory["learned_patterns"]) > 100:
                self.memory["learned_patterns"].sort(key=lambda x: x["quality"], reverse=True)
                self.memory["learned_patterns"] = self.memory["learned_patterns"][:100]
            
            self.save_memory()

if __name__ == "__main__":
    # Test the bot
    bot = ConversationalIonaBot()
    
    print("\n🎯 Testing Conversational Iona")
    print("=" * 60)
    
    test_inputs = [
        "What's your name?",
        "Hey there",
        "You're sexy",
        "I want to know you better",
        "What are you thinking about?"
    ]
    
    for test_input in test_inputs:
        print(f"\n💬 Human: {test_input}")
        response = bot.generate_response(test_input)
        print(f"💋 Iona: {response}")

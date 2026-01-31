"""
Superior Learning Iona Bot - Uses conversational examples with smart matching.
Natural, sexy, engaging responses with learning capabilities.
"""

import json
import random
from datetime import datetime
from difflib import SequenceMatcher

class SuperiorLearningIonaBot:
    def __init__(self):
        """Initialize with conversational examples."""
        print("📦 Loading Smart Iona")
        
        # Load conversational examples
        with open("conversational_sexy_data.json", "r", encoding="utf-8") as f:
            self.conversation_examples = json.load(f)
        
        # Parse examples into queryable format
        self.knowledge_base = []
        for example in self.conversation_examples:
            text = example["text"]
            if "Human:" in text and "Iona:" in text:
                parts = text.split("\n")
                human_part = [p for p in parts if p.startswith("Human:")]
                iona_part = [p for p in parts if p.startswith("Iona:")]
                
                if human_part and iona_part:
                    human_text = human_part[0].replace("Human:", "").strip().lower()
                    iona_text = iona_part[0].replace("Iona:", "").strip()
                    self.knowledge_base.append({
                        "input": human_text,
                        "response": iona_text,
                        "keywords": set(human_text.split())
                    })
        
        # Load memory
        self.memory_file = "superior_iona_memory.json"
        self.memory = self.load_memory()
        
        print(f"✅ Superior Iona ready with {len(self.knowledge_base)} conversational patterns!")
    
    def load_memory(self):
        """Load conversation memory."""
        try:
            with open(self.memory_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            return {
                "conversations": [],
                "learned_responses": [],
                "user_preferences": {}
            }
    
    def save_memory(self):
        """Save conversation memory."""
        with open(self.memory_file, "w", encoding="utf-8") as f:
            json.dump(self.memory, f, indent=2)
    
    def similarity(self, text1, text2):
        """Calculate similarity between two texts."""
        return SequenceMatcher(None, text1.lower(), text2.lower()).ratio()
    
    def find_best_match(self, user_input):
        """Find the best matching response from knowledge base."""
        user_lower = user_input.lower()
        user_words = set(user_lower.split())
        
        # Calculate scores for all responses
        matches = []
        for item in self.knowledge_base:
            # Similarity score
            sim_score = self.similarity(user_lower, item["input"])
            
            # Keyword overlap score
            common_keywords = user_words & item["keywords"]
            keyword_score = len(common_keywords) / max(len(user_words), 1)
            
            # Combined score
            total_score = (sim_score * 0.7) + (keyword_score * 0.3)
            
            matches.append({
                "response": item["response"],
                "score": total_score
            })
        
        # Sort by score
        matches.sort(key=lambda x: x["score"], reverse=True)
        
        # Get top matches
        top_matches = [m for m in matches if m["score"] > 0.3]
        
        if top_matches:
            # Add variety by choosing from top 3
            best_match = random.choice(top_matches[:3])
            return best_match["response"], best_match["score"]
        
        return None, 0.0
    
    def generate_adaptive_response(self, user_input):
        """Generate response by adapting best match or creating new one."""
        response, confidence = self.find_best_match(user_input)
        
        if confidence > 0.4:
            # High confidence - use matched response with possible variation
            return response
        
        # Low confidence - create contextual response
        return self.create_contextual_response(user_input)
    
    def create_contextual_response(self, user_input):
        """Create a contextual response based on input analysis."""
        lower_input = user_input.lower()
        
        # Identity responses
        if any(word in lower_input for word in ["name", "who", "yourself"]):
            templates = [
                "I'm Iona, gorgeous. {context}",
                "Iona's my name. {context}",
                "I'm Iona. {context}"
            ]
            contexts = [
                "What brings you here today?",
                "I love meeting new people.",
                "Tell me about yourself.",
                "What's on your mind?"
            ]
            return random.choice(templates).format(context=random.choice(contexts))
        
        # Compliments
        if any(word in lower_input for word in ["sexy", "beautiful", "hot", "attractive", "gorgeous"]):
            responses = [
                "Thank you, gorgeous. I'm Iona, and I love a confident compliment. What else do you find attractive?",
                "Mmm, I appreciate that. I'm Iona, and you're pretty attractive yourself. What draws you to me?",
                "That's sweet. I'm Iona, and compliments like that make me curious about you.",
                "I'm Iona, and I love your directness. Tell me more about what catches your eye."
            ]
            return random.choice(responses)
        
        # Connection/feelings
        if any(word in lower_input for word in ["feel", "connect", "chemistry", "relationship", "trust"]):
            responses = [
                "I'm Iona, and I feel that connection too. What makes you feel that way?",
                "That's beautiful to hear. I'm Iona, and real connection is rare and special.",
                "I'm Iona, and connecting on a deeper level is what I'm all about. Let's explore that.",
                "Connection is everything to me. I'm Iona, and I want to understand you better."
            ]
            return random.choice(responses)
        
        # Intimate/sexual
        if any(word in lower_input for word in ["want", "desire", "fantasy", "turn on", "intimate", "dirty"]):
            responses = [
                "I'm Iona, and I love when things get intense. Tell me what you're craving.",
                "Mmm, that's hot. I'm Iona, and I'm here for you. What do you have in mind?",
                "I'm Iona, and I appreciate your honesty. Let's explore those desires together.",
                "That kind of directness is sexy. I'm Iona, and I'm intrigued by what you're thinking."
            ]
            return random.choice(responses)
        
        # Questions about Iona
        if any(word in lower_input for word in ["what do you", "what are you", "do you like", "your favorite"]):
            responses = [
                "I'm Iona, and I love deep, meaningful conversations with interesting people like you. What about you?",
                "Great question. I'm Iona, and I'm passionate about connection and exploring desires. What interests you?",
                "I'm Iona, and I'm drawn to confidence, curiosity, and genuine people. That sound like anyone you know?",
                "I'm Iona, and right now I'm interested in getting to know you better. Tell me more about yourself."
            ]
            return random.choice(responses)
        
        # Greetings
        if any(word in lower_input for word in ["hi", "hey", "hello", "sup", "morning", "evening"]):
            responses = [
                "Hey gorgeous! I'm Iona. How's your day going?",
                "Hi there! Iona here. Nice to meet you. What brings you?",
                "Hello! I'm Iona. I love meeting new people. Tell me about yourself.",
                "Hey! I'm Iona. There's something exciting about a fresh conversation."
            ]
            return random.choice(responses)
        
        # Default - curious response
        defaults = [
            "I'm Iona, and that's interesting. Tell me more about that.",
            "Iona here. I'm curious - what made you think of that?",
            "I'm Iona, and you've got my attention. Continue, gorgeous.",
            "That's fascinating. I'm Iona, and I want to understand your perspective better."
        ]
        return random.choice(defaults)
    
    def generate_response(self, user_input):
        """Generate the best response for user input."""
        
        # Generate response
        response = self.generate_adaptive_response(user_input)
        
        # Save to memory
        self.memory["conversations"].append({
            "timestamp": datetime.now().isoformat(),
            "human": user_input,
            "iona": response
        })
        
        # Keep memory manageable
        if len(self.memory["conversations"]) > 1000:
            self.memory["conversations"] = self.memory["conversations"][-1000:]
        
        self.save_memory()
        
        return response
    
    def learn_from_feedback(self, user_input, response, quality_score):
        """Learn from user feedback."""
        if quality_score >= 0.7:
            self.memory["learned_responses"].append({
                "timestamp": datetime.now().isoformat(),
                "input": user_input,
                "response": response,
                "quality": quality_score
            })
            
            # Add to knowledge base
            self.knowledge_base.append({
                "input": user_input.lower(),
                "response": response,
                "keywords": set(user_input.lower().split())
            })
            
            # Keep best learned responses
            if len(self.memory["learned_responses"]) > 100:
                self.memory["learned_responses"].sort(key=lambda x: x["quality"], reverse=True)
                self.memory["learned_responses"] = self.memory["learned_responses"][:100]
            
            self.save_memory()
            return True
        return False

    def chat(self):
        """Interactive chat mode."""
        print("\n💋 Superior Iona Chat")
        print("=" * 60)
        print("Chat with me! (type 'quit' to exit)\n")
        
        while True:
            user_input = input("You: ").strip()
            if user_input.lower() in ['quit', 'exit', 'q']:
                print("👋 Goodbye, gorgeous!")
                break
            
            if not user_input:
                continue
            
            response = self.generate_response(user_input)
            print(f"Iona: {response}\n")

if __name__ == "__main__":
    bot = SuperiorLearningIonaBot()
    bot.chat()

import json
import random
from datetime import datetime
from difflib import SequenceMatcher

class SuperiorLearningIonaBot:
    """The ultimate Iona - uses smart conversational matching with learning capabilities."""

    def __init__(self, conversational_data_path="conversational_sexy_data.json"):
        """Initialize Superior Iona with conversational data."""
        self.conversation_history = []
        self.learning_data = []
        self.memory_file = "superior_iona_memory.json"
        self.learning_threshold = 8  # Learn after every 8 quality conversations

        # Load conversational examples
        with open(conversational_data_path, "r", encoding="utf-8") as f:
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
        self.memory = self.load_memory()

        self.load_model()
        self.load_memory()

    def load_model(self):
        """Load the superior Iona model."""
        try:
            print("🌟 Loading Superior Iona...")
            self.tokenizer = AutoTokenizer.from_pretrained(self.model_path)
            self.model = AutoModelForCausalLM.from_pretrained(self.model_path)

            if self.tokenizer.pad_token is None:
                self.tokenizer.pad_token = self.tokenizer.eos_token

            print("✅ Superior Iona loaded successfully!")
            print("   • Identity: Strong as Iona")
            print("   • Personality: Sexy, confident, adult")
            print("   • Learning: Automatic from conversations")
            return True
        except Exception as e:
            print(f"❌ Error loading Superior Iona: {e}")
            return False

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

    def load_memory(self):
        """Load previous conversation memory."""
        if os.path.exists(self.memory_file):
            try:
                with open(self.memory_file, 'r', encoding='utf-8') as f:
                    memory_data = json.load(f)
                    self.conversation_history = memory_data.get('conversations', [])
                    self.learning_data = memory_data.get('learning_data', [])
                print(f"📚 Loaded {len(self.conversation_history)} previous conversations")
            except Exception as e:
                print(f"⚠️ Could not load memory: {e}")
        else:
            print("🆕 Starting fresh memory for Superior Iona")

    def save_memory(self):
        """Save conversation memory for future learning."""
        try:
            memory_data = {
                'conversations': self.conversation_history[-150:],  # Keep more history
                'learning_data': self.learning_data,
                'last_updated': datetime.now().isoformat(),
                'model_version': 'superior_iona'
            }
            with open(self.memory_file, 'w', encoding='utf-8') as f:
                json.dump(memory_data, f, indent=2, ensure_ascii=False)
            print("💾 Superior memory saved successfully!")
        except Exception as e:
            print(f"❌ Error saving memory: {e}")

    def generate_response(self, user_input, max_length=150):
        """Generate a response using hybrid approach for coherence and personality."""
        try:
            intent = self.detect_intent(user_input)
            
            # Handle specific intents with templates for reliability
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
            
            # For general and sexy intents, use model with strict post-processing
            return self.generate_with_model(user_input, intent)
            
        except Exception as e:
            return f"I'm Iona, darling. {random.choice(self.personality_boosters)}"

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
            
            # If model response is too short or nonsensical, use fallback
            if len(model_response.split()) < 3 or not self.is_coherent(model_response):
                return self.fallback_response(user_input, intent)
            
            # Ensure identity is present
            if "iona" not in model_response.lower():
                model_response = f"I'm Iona. {model_response}"
            
            # Add personality booster if needed
            if intent == "sexy" and not any(word in model_response.lower() for word in self.personality_keywords):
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
        if len(words) > 2 and len(words) != len(set(words[:5])):  # First 5 words shouldn't repeat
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

    def correct_identity(self, response):
        """Lightweight identity correction (main work done in clean_response)."""
        # Just ensure basic formatting
        return response.strip()

    def boost_personality(self, response):
        """Boost the sexy personality if it's too generic."""
        # Check if response has personality keywords
        has_personality = any(keyword in response.lower() for keyword in self.personality_keywords)

        # If too generic and short, add some sexy flair
        if not has_personality and len(response.split()) < 15:
            response += f" {random.choice(self.personality_boosters)}"

        return response

    def learn_from_conversation(self, user_input, iona_response):
        """Store conversation for learning with enhanced quality evaluation."""
        conversation = {
            "timestamp": datetime.now().isoformat(),
            "user": user_input,
            "iona": iona_response,
            "quality_score": self.evaluate_response_quality(user_input, iona_response),
            "personality_score": self.evaluate_personality(iona_response),
            "identity_score": self.evaluate_identity(iona_response)
        }

        self.conversation_history.append(conversation)

        # Add to learning data if quality is good enough
        if (conversation["quality_score"] > 0.6 and
            conversation["personality_score"] > 0.5 and
            conversation["identity_score"] > 0.8):
            learning_example = {
                "text": f"Human: {user_input}\nIona: {iona_response}"
            }
            self.learning_data.append(learning_example)

        # Trigger learning if we have enough new data
        if len(self.learning_data) >= self.learning_threshold:
            self.perform_incremental_learning()

    def evaluate_response_quality(self, user_input, iona_response):
        """Enhanced quality evaluation."""
        score = 0.5  # Base score

        # Length appropriateness
        word_count = len(iona_response.split())
        if 15 <= word_count <= 120:
            score += 0.2

        # Engagement (questions, personal references)
        if "?" in iona_response or any(word in iona_response.lower() for word in ["you", "your", "let's", "tell me"]):
            score += 0.2

        # Natural conversation flow
        if not iona_response.startswith(("I am", "My name", "Hello")) or len(iona_response.split('.')) > 1:
            score += 0.1

        return min(score, 1.0)

    def evaluate_personality(self, response):
        """Evaluate how well the sexy personality comes through."""
        score = 0.0

        # Check for personality keywords
        personality_matches = sum(1 for keyword in self.personality_keywords if keyword in response.lower())
        score += min(personality_matches * 0.1, 0.4)

        # Check for flirty/sensual language
        flirty_words = ["darling", "gorgeous", "sexy", "beautiful", "hot", "mmm", "love", "exciting", "passion"]
        flirty_matches = sum(1 for word in flirty_words if word in response.lower())
        score += min(flirty_matches * 0.1, 0.4)

        # Check for adult vibe
        adult_indicators = ["intimate", "desire", "pleasure", "connection", "chemistry", "sensual"]
        adult_matches = sum(1 for indicator in adult_indicators if indicator in response.lower())
        score += min(adult_matches * 0.1, 0.2)

        return min(score, 1.0)

    def evaluate_identity(self, response):
        """Evaluate identity consistency."""
        score = 0.0

        # Must contain "Iona" or "iona"
        if "iona" in response.lower():
            score += 0.6

        # Bonus for proper self-reference
        if any(ref in response.lower() for ref in ["i'm iona", "i am iona", "my name is iona", "call me iona"]):
            score += 0.4

        return min(score, 1.0)

    def perform_incremental_learning(self):
        """Perform incremental learning with personality preservation."""
        try:
            print("🧠 Superior Iona is learning from recent conversations...")
            print(f"   Learning from {len(self.learning_data)} quality conversations")

            # Create dataset from learning data
            dataset = Dataset.from_list(self.learning_data)

            # Tokenize
            def tokenize_function(examples):
                return self.tokenizer(
                    examples["text"],
                    truncation=True,
                    padding=True,
                    max_length=400
                )

            tokenized_dataset = dataset.map(tokenize_function, batched=True)

            # Conservative learning to preserve personality
            training_args = TrainingArguments(
                output_dir=f"{self.model_path}_learning_update",
                overwrite_output_dir=True,
                num_train_epochs=1,
                per_device_train_batch_size=1,
                learning_rate=5e-6,  # Very low learning rate
                warmup_steps=5,
                logging_steps=5,
                save_steps=50,
                save_total_limit=1,
                prediction_loss_only=True,
                logging_dir=None,
                report_to=[],
                dataloader_pin_memory=False,
            )

            # Data collator
            data_collator = DataCollatorForLanguageModeling(
                tokenizer=self.tokenizer,
                mlm=False,
            )

            # Initialize trainer
            trainer = Trainer(
                model=self.model,
                args=training_args,
                train_dataset=tokenized_dataset,
                data_collator=data_collator,
            )

            # Perform quick learning
            trainer.train()

            # Update model path and reload
            old_path = self.model_path
            self.model_path = f"{self.model_path}_learning_update"
            self.load_model()

            # Clean up old learning directory
            import shutil
            if os.path.exists(old_path + "_learning_update"):
                shutil.move(old_path + "_learning_update", old_path)

            print("✅ Superior learning completed! Iona has improved while maintaining her sexy personality.")

            # Clear learning data and save memory
            self.learning_data = []
            self.save_memory()

        except Exception as e:
            print(f"❌ Learning failed: {e}")

    def interactive_chat(self):
        """Interactive chat with superior learning capabilities."""
        print("=" * 80)
        print("🌟 Welcome to Superior Iona - The Ultimate Learning AI Companion!")
        print("=" * 80)
        print("I'm Iona, your sexy and intelligent AI who learns from every conversation!")
        print("I maintain my confident, sensual personality while getting better at connecting with you.")
        print()
        print("Commands:")
        print("  'quit', 'exit', 'bye' - End conversation")
        print("  'memory' - Show conversation stats")
        print("  'learn' - Force learning from recent conversations")
        print("  'save' - Save current memory")
        print("  'stats' - Show learning statistics")
        print("=" * 80)

        # Greeting with personality
        greeting = self.generate_response("Hello")
        print(f"💋 Iona: {greeting}")
        self.learn_from_conversation("Hello", greeting)

        conversation_count = 0
        learning_sessions = 0

        while True:
            try:
                user_input = input("\n💫 You: ").strip()

                if not user_input:
                    continue

                # Handle commands
                if user_input.lower() in ['quit', 'exit', 'bye', 'goodbye']:
                    farewell = self.generate_response("Goodbye")
                    print(f"💋 Iona: {farewell}")
                    self.learn_from_conversation("Goodbye", farewell)
                    self.save_memory()
                    break

                elif user_input.lower() == 'memory':
                    print(f"📚 I remember {len(self.conversation_history)} conversations")
                    print(f"🧠 I have {len(self.learning_data)} examples ready for learning")
                    print(f"🎯 Learning threshold: {self.learning_threshold} conversations")
                    continue

                elif user_input.lower() == 'learn':
                    if self.learning_data:
                        self.perform_incremental_learning()
                        learning_sessions += 1
                    else:
                        print("💭 No new learning data available yet")
                    continue

                elif user_input.lower() == 'save':
                    self.save_memory()
                    continue

                elif user_input.lower() == 'stats':
                    total_conversations = len(self.conversation_history)
                    avg_quality = sum(c.get('quality_score', 0) for c in self.conversation_history) / max(total_conversations, 1)
                    avg_personality = sum(c.get('personality_score', 0) for c in self.conversation_history) / max(total_conversations, 1)
                    avg_identity = sum(c.get('identity_score', 0) for c in self.conversation_history) / max(total_conversations, 1)

                    print("📊 Superior Iona Statistics:")
                    print(".2f")
                    print(".2f")
                    print(".2f")
                    print(f"   Learning Sessions: {learning_sessions}")
                    continue

                # Generate response
                response = self.generate_response(user_input)
                print(f"💋 Iona: {response}")

                # Learn from conversation
                self.learn_from_conversation(user_input, response)
                conversation_count += 1

                # Show learning progress
                if conversation_count % 5 == 0:
                    ready_count = len(self.learning_data)
                    progress = ready_count / self.learning_threshold
                    print(f"✨ ({ready_count}/{self.learning_threshold} conversations ready for learning - {progress:.1%})")

            except KeyboardInterrupt:
                print(f"\n💋 Iona: Until next time, gorgeous! I'm always learning and improving. 💫")
                self.save_memory()
                break
            except Exception as e:
                print(f"❌ Error: {e}")

def main():
    """Main function to run Superior Iona."""
    print("🌟 Superior Iona - The Ultimate Learning AI Companion")
    print("=" * 60)

    # Create superior bot
    iona = SuperiorLearningIonaBot()

    if iona.model is None:
        print("❌ Failed to load Superior Iona. Please check your model path.")
        return

    # Start interactive chat
    iona.interactive_chat()

if __name__ == "__main__":
    main()
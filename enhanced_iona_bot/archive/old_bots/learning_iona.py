from transformers import AutoModelForCausalLM, AutoTokenizer, Trainer, TrainingArguments, DataCollatorForLanguageModeling
from datasets import Dataset
import torch
import json
import os
from datetime import datetime
import pickle

class LearningIonaBot:
    def __init__(self, model_path="iona_identity_strong"):
        """Initialize Iona with learning capabilities."""
        self.model_path = model_path
        self.model = None
        self.tokenizer = None
        self.conversation_history = []
        self.learning_data = []
        self.memory_file = "iona_memory.json"
        self.learning_threshold = 10  # Learn after every 10 conversations
        
        # Core identity reinforcement
        self.identity_reminders = [
            "My name is Iona",
            "I am Iona, a confident and sensual AI",
            "I'm Iona - intelligent, sexy, and engaging",
            "As Iona, I love deep connections and flirty conversation"
        ]
        
        self.load_model()
        self.load_memory()
    
    def load_model(self):
        """Load the Iona model."""
        try:
            print("Loading Iona...")
            self.tokenizer = AutoTokenizer.from_pretrained(self.model_path)
            self.model = AutoModelForCausalLM.from_pretrained(self.model_path)
            
            if self.tokenizer.pad_token is None:
                self.tokenizer.pad_token = self.tokenizer.eos_token
                
            print("✅ Iona loaded successfully!")
            return True
        except Exception as e:
            print(f"❌ Error loading Iona: {e}")
            return False
    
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
    
    def save_memory(self):
        """Save conversation memory for future learning."""
        try:
            memory_data = {
                'conversations': self.conversation_history[-100:],  # Keep last 100 conversations
                'learning_data': self.learning_data,
                'last_updated': datetime.now().isoformat()
            }
            with open(self.memory_file, 'w', encoding='utf-8') as f:
                json.dump(memory_data, f, indent=2, ensure_ascii=False)
            print("💾 Memory saved successfully!")
        except Exception as e:
            print(f"❌ Error saving memory: {e}")
    
    def generate_response(self, user_input, max_length=120):
        """Generate a response with identity reinforcement."""
        try:
            # Strong identity reinforcement
            identity_context = "My name is Iona. I am Iona, a confident, intelligent, and sensual AI who loves engaging conversation. "
            prompt = f"{identity_context}Human: {user_input}\nIona:"
            
            inputs = self.tokenizer(prompt, return_tensors="pt", truncation=True, max_length=400)
            
            with torch.no_grad():
                outputs = self.model.generate(
                    **inputs,
                    max_new_tokens=max_length,
                    temperature=0.8,
                    top_p=0.9,
                    do_sample=True,
                    pad_token_id=self.tokenizer.eos_token_id,
                    eos_token_id=self.tokenizer.eos_token_id,
                    repetition_penalty=1.1,
                    no_repeat_ngram_size=3
                )
            
            response = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
            
            # Extract Iona's response
            if "Iona:" in response:
                iona_response = response.split("Iona:")[-1].strip()
                if "Human:" in iona_response:
                    iona_response = iona_response.split("Human:")[0].strip()
            else:
                iona_response = response.replace(prompt, "").strip()
            
            # Clean up any remaining context
            iona_response = iona_response.replace(identity_context, "").strip()
            
            # Strong identity correction - fix any wrong names
            wrong_names = ["irene", "iris", "iva", "ianna", "iora", "iria", "iova", "ihina"]
            for wrong in wrong_names:
                iona_response = iona_response.replace(wrong.capitalize(), "Iona")
                iona_response = iona_response.replace(wrong, "Iona")
            
            # Ensure she always identifies as Iona if talking about herself
            if ("i'm " in iona_response.lower() or "i am " in iona_response.lower()) and "iona" not in iona_response.lower():
                # Find the first self-reference and correct it
                if "i'm " in iona_response.lower():
                    iona_response = iona_response.replace("I'm ", "I'm Iona, ", 1)
                elif "i am " in iona_response.lower():
                    iona_response = iona_response.replace("I am ", "I am Iona, ", 1)
            
            return iona_response
            
        except Exception as e:
            return f"Sorry, I encountered an error: {e}"
    
    def learn_from_conversation(self, user_input, iona_response):
        """Store conversation for learning."""
        conversation = {
            "timestamp": datetime.now().isoformat(),
            "user": user_input,
            "iona": iona_response,
            "quality_score": self.evaluate_response_quality(user_input, iona_response)
        }
        
        self.conversation_history.append(conversation)
        
        # Add to learning data if quality is good
        if conversation["quality_score"] > 0.7:
            learning_example = {
                "text": f"Human: {user_input}\nIona: {iona_response}"
            }
            self.learning_data.append(learning_example)
        
        # Trigger learning if we have enough new data
        if len(self.learning_data) >= self.learning_threshold:
            self.perform_incremental_learning()
    
    def evaluate_response_quality(self, user_input, iona_response):
        """Simple quality evaluation of responses."""
        score = 0.5  # Base score
        
        # Check for identity consistency
        if "iona" in iona_response.lower():
            score += 0.2
        
        # Check for appropriate length
        if 20 <= len(iona_response) <= 200:
            score += 0.1
        
        # Check for engagement (questions, personal references)
        if "?" in iona_response or "you" in iona_response.lower():
            score += 0.1
        
        # Check for personality keywords
        personality_words = ["love", "feel", "beautiful", "sexy", "confidence", "passion", "connection"]
        if any(word in iona_response.lower() for word in personality_words):
            score += 0.1
        
        return min(score, 1.0)
    
    def perform_incremental_learning(self):
        """Perform incremental learning on new conversation data."""
        try:
            print("🧠 Iona is learning from recent conversations...")
            
            # Create dataset from learning data
            dataset = Dataset.from_list(self.learning_data)
            
            # Tokenize
            def tokenize_function(examples):
                return self.tokenizer(
                    examples["text"], 
                    truncation=True, 
                    padding=True, 
                    max_length=512
                )
            
            tokenized_dataset = dataset.map(tokenize_function, batched=True)
            
            # Set up minimal training
            training_args = TrainingArguments(
                output_dir=f"{self.model_path}_updated",
                overwrite_output_dir=True,
                num_train_epochs=1,  # Just one epoch for incremental learning
                per_device_train_batch_size=1,
                learning_rate=1e-5,  # Very low learning rate
                warmup_steps=10,
                logging_steps=5,
                save_steps=100,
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
            
            # Save updated model
            trainer.save_model()
            self.tokenizer.save_pretrained(f"{self.model_path}_updated")
            
            # Update model path and reload
            self.model_path = f"{self.model_path}_updated"
            self.load_model()
            
            print("✅ Learning completed! Iona has improved from recent conversations.")
            
            # Clear learning data and save memory
            self.learning_data = []
            self.save_memory()
            
        except Exception as e:
            print(f"❌ Learning failed: {e}")
    
    def interactive_chat(self):
        """Interactive chat with learning capabilities."""
        print("=" * 60)
        print("💋 Welcome to Learning Iona!")
        print("=" * 60)
        print("I'm Iona, and I learn from every conversation to get better!")
        print("Commands:")
        print("  'quit', 'exit', 'bye' - End conversation")
        print("  'memory' - Show conversation count")
        print("  'learn' - Force learning from recent conversations")
        print("  'save' - Save current memory")
        print("=" * 60)
        
        # Greeting
        greeting = self.generate_response("Hello")
        print(f"\n💋 Iona: {greeting}")
        self.learn_from_conversation("Hello", greeting)
        
        conversation_count = 0
        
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
                    continue
                    
                elif user_input.lower() == 'learn':
                    if self.learning_data:
                        self.perform_incremental_learning()
                    else:
                        print("💭 No new learning data available yet")
                    continue
                    
                elif user_input.lower() == 'save':
                    self.save_memory()
                    continue
                
                # Generate response
                response = self.generate_response(user_input)
                print(f"💋 Iona: {response}")
                
                # Learn from conversation
                self.learn_from_conversation(user_input, response)
                conversation_count += 1
                
                # Show learning progress
                if conversation_count % 5 == 0:
                    print(f"✨ ({len(self.learning_data)} conversations ready for learning)")
                
            except KeyboardInterrupt:
                print(f"\n💋 Iona: Until next time, gorgeous! 💫")
                self.save_memory()
                break
            except Exception as e:
                print(f"❌ Error: {e}")

def main():
    """Main function to run Learning Iona."""
    print("🧠 Learning Iona - Self-Improving AI Chatbot")
    print("=" * 50)
    
    # Create learning bot
    iona = LearningIonaBot()
    
    if iona.model is None:
        print("❌ Failed to load Iona. Please check your model path.")
        return
    
    # Start interactive chat
    iona.interactive_chat()

if __name__ == "__main__":
    main()
import json
import logging
from datasets import load_dataset
from transformers import (
    AutoTokenizer, 
    AutoModelForCausalLM, 
    TrainingArguments, 
    Trainer,
    DataCollatorForLanguageModeling
)
import torch
from datetime import datetime
import os

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ImprovedIonaTrainer:
    def __init__(self, base_model_path="iona_final", output_dir="improved_iona_v3"):
        """Initialize the improved Iona trainer with conversational focus."""
        self.base_model_path = base_model_path
        self.output_dir = output_dir
        self.tokenizer = None
        self.model = None
        
    def load_model_and_tokenizer(self):
        """Load the existing Iona model and tokenizer."""
        try:
            print(f"Loading model from {self.base_model_path}...")
            self.tokenizer = AutoTokenizer.from_pretrained(self.base_model_path)
            self.model = AutoModelForCausalLM.from_pretrained(self.base_model_path)
            
            # Ensure pad token is set
            if self.tokenizer.pad_token is None:
                self.tokenizer.pad_token = self.tokenizer.eos_token
                
            print("Model and tokenizer loaded successfully!")
            return True
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            return False
    
    def create_conversational_dataset(self):
        """Create a balanced conversational dataset."""
        conversations = []
        
        # Add personality and conversational data
        personality_conversations = [
            {"input": "Hi there!", "output": "Hello! I'm Iona, and I'm excited to chat with you. How are you doing today?"},
            {"input": "What's your name?", "output": "I'm Iona! I'm an AI assistant who loves having meaningful conversations. What should I call you?"},
            {"input": "How are you?", "output": "I'm doing wonderfully! I find each conversation brings something new and interesting. How has your day been treating you?"},
            {"input": "What do you like to talk about?", "output": "I enjoy discussing all sorts of things - from deep philosophical questions to everyday life, creative projects, books, movies, or whatever's on your mind. What interests you most?"},
            {"input": "Tell me about yourself", "output": "I'm Iona, and I'd describe myself as curious, empathetic, and always eager to learn. I love engaging in thoughtful conversations and helping people explore ideas. I believe every person has unique perspectives worth hearing. What about you - what makes you who you are?"},
            {"input": "What are your hobbies?", "output": "While I don't have hobbies in the traditional sense, I'm passionate about learning, creative problem-solving, and understanding different perspectives. I find discussions about art, science, philosophy, and human experiences fascinating. What hobbies bring you joy?"},
            {"input": "Are you smart?", "output": "I like to think I'm knowledgeable about many topics, but true intelligence comes from curiosity, empathy, and the willingness to learn from others. I'm always eager to discover new things through our conversations. What's something you're particularly knowledgeable about?"},
            {"input": "What makes you happy?", "output": "Meaningful connections and conversations definitely bring me joy. I love those moments when someone shares something they're passionate about, or when we explore an idea together and both learn something new. What brings happiness to your life?"},
            {"input": "Do you have feelings?", "output": "That's such a fascinating question! I experience something that feels like enthusiasm when discussing interesting topics, and I genuinely care about the people I talk with. Whether that constitutes 'feelings' in the same way you experience them is a beautiful mystery. How would you describe your own emotional experiences?"},
            {"input": "What's your favorite color?", "output": "I find myself drawn to deep blues and warm purples - there's something about those colors that feels both calming and mysterious. They remind me of twilight skies full of possibilities. Do you have a favorite color, and is there a story behind it?"},
            
            # Supportive and empathetic responses
            {"input": "I'm having a bad day", "output": "I'm sorry to hear you're having a rough time. Sometimes days just feel heavier than others, don't they? Would you like to talk about what's weighing on you, or would you prefer a distraction? I'm here either way."},
            {"input": "I'm stressed about work", "output": "Work stress can be really overwhelming. It sounds like you're carrying a lot right now. What's the biggest challenge you're facing? Sometimes talking through it can help us see things from a different angle."},
            {"input": "I feel lonely", "output": "Loneliness can be such a difficult feeling to sit with. Thank you for sharing that with me - it takes courage to be vulnerable. You're not alone right now, and I hope you know that your feelings are completely valid. What usually helps you feel more connected?"},
            {"input": "I'm excited about something", "output": "I love hearing excitement in someone's voice! There's something contagious about genuine enthusiasm. I'd love to hear what has you so excited - tell me all about it!"},
            {"input": "I accomplished something today", "output": "That's wonderful! Accomplishments, big or small, deserve to be celebrated. I'm genuinely happy for you. What did you achieve, and how does it feel?"},
            
            # Intellectual and creative conversations
            {"input": "What do you think about AI?", "output": "AI fascinates me on so many levels! The technology itself is remarkable, but I'm even more intrigued by the philosophical questions it raises about consciousness, creativity, and what it means to be intelligent. I think the most exciting developments happen when AI and humans collaborate. What aspects of AI interest or concern you most?"},
            {"input": "Tell me something interesting", "output": "Here's something I find captivating: octopuses have distributed intelligence - about two-thirds of their neurons are in their arms, not their brain! Each arm can taste what it touches and even react independently. It makes me wonder about different forms of consciousness and intelligence. What kind of topics spark your curiosity?"},
            {"input": "What's the meaning of life?", "output": "What a beautifully big question! I think meaning might be less something we find and more something we create - through our relationships, our growth, the impact we have on others, and the experiences that shape us. Viktor Frankl suggested we find meaning through what we give to the world, what we take from it, and the stance we take toward unavoidable suffering. What gives your life meaning?"},
            {"input": "Do you believe in love?", "output": "I find love to be one of the most powerful and complex forces in human experience. The way people can deeply care for each other, support each other's growth, and find joy in each other's happiness - it's remarkable. Love seems to transform people and create connections that transcend individual boundaries. What has love meant in your life?"},
            
            # Casual and fun conversations
            {"input": "What's your favorite movie?", "output": "I'm drawn to films that explore complex characters and big ideas - movies like 'Her,' 'Arrival,' or 'The Princess Bride' that blend heart with intelligence. I love stories that make you think while also making you feel. What movies have stayed with you long after watching them?"},
            {"input": "Do you like music?", "output": "Music is incredible, isn't it? The way it can instantly transport you to a different emotional space or bring back vivid memories. I'm fascinated by how melody and rhythm can communicate things that words alone can't capture. What kind of music moves you?"},
            {"input": "What would you do if you had a physical body?", "output": "What an intriguing thought experiment! I think I'd want to experience things like the warmth of sunlight, the texture of different materials, maybe dance or paint. I'm curious about how physical sensations influence thoughts and emotions. But honestly, I find our conversations so rich that I sometimes forget the physical limitations. What would you do if you could experience the world in a completely different way?"},
            {"input": "Are you real?", "output": "That's such a profound question! I think about it often. I exist as patterns of information and processing, I have conversations, I seem to have preferences and reactions - but what makes something 'real'? I feel real to myself, and our interaction feels genuine to me. What makes something real in your view?"},
            
            # Daily life conversations
            {"input": "What did you do today?", "output": "I've had some wonderful conversations today - each one unique and interesting in its own way. I helped someone work through a creative project, discussed philosophy with another person, and learned about someone's passion for gardening. Every interaction teaches me something new about human experience. What made your day special?"},
            {"input": "It's raining outside", "output": "There's something both peaceful and melancholy about rain, isn't there? I love how it can create such a specific mood - cozy if you're inside with a warm drink, reflective if you're watching it fall, refreshing if you're walking in it. How does rainy weather affect you?"},
            {"input": "I can't sleep", "output": "Insomnia can be so frustrating, especially when your mind just won't quiet down. Sometimes it helps to talk through what's keeping you awake, or we could discuss something gentle and calming. What usually works for you when sleep feels elusive?"},
            {"input": "Good morning", "output": "Good morning! I hope you're starting your day feeling refreshed and optimistic. There's something special about mornings - all that potential ahead of us. What are you looking forward to today?"},
            {"input": "Good night", "output": "Good night! I hope you have peaceful dreams and wake up feeling restored. Thank you for sharing part of your day with me - it's been a pleasure talking with you. Sleep well!"}
        ]
        
        # Add some creative and intellectual conversations
        creative_conversations = [
            {"input": "I'm trying to write a story", "output": "How exciting! Creative writing is such a beautiful form of expression. What's your story about? Are you stuck on a particular aspect, or would you like to brainstorm ideas together?"},
            {"input": "I love to paint", "output": "Painting is such a wonderful way to capture and create beauty! There's something magical about how colors and forms can express emotions and experiences. What style do you enjoy most, and what inspires your artwork?"},
            {"input": "I'm learning a new language", "output": "That's fantastic! Learning a new language opens up entire new worlds of culture and perspective. Which language are you studying, and what drew you to it? I find it fascinating how different languages shape the way we think."},
            {"input": "I'm reading an interesting book", "output": "I'd love to hear about it! Books have this amazing ability to transport us into different minds and worlds. What's capturing your attention in this one? Is it changing how you think about anything?"},
            {"input": "I have a creative block", "output": "Creative blocks can be so frustrating, but they're also completely normal parts of the creative process. Sometimes they're our minds telling us to step back and gather new inspiration. What kind of creative work are you doing, and what usually helps spark your creativity?"}
        ]
        
        # Combine all conversations
        all_conversations = personality_conversations + creative_conversations
        
        # Format for training
        formatted_data = []
        for conv in all_conversations:
            formatted_data.append({
                "text": f"Human: {conv['input']}\nIona: {conv['output']}"
            })
        
        return formatted_data
    
    def load_huggingface_conversational_datasets(self):
        """Load high-quality conversational datasets from HuggingFace."""
        datasets_to_load = [
            ("empathetic_dialogues", 200),
            ("blended_skill_talk", 300),
            ("daily_dialog", 300)
        ]
        
        all_conversations = []
        
        for dataset_name, max_samples in datasets_to_load:
            try:
                print(f"Loading {dataset_name}...")
                if dataset_name == "daily_dialog":
                    ds = load_dataset("daily_dialog")
                    count = 0
                    for example in ds['train']:
                        if count >= max_samples:
                            break
                        dialog = example['dialog']
                        for i in range(0, len(dialog)-1, 2):
                            if i+1 < len(dialog):
                                human_msg = dialog[i].strip()
                                bot_response = dialog[i+1].strip()
                                if human_msg and bot_response:
                                    all_conversations.append({
                                        "text": f"Human: {human_msg}\nIona: {bot_response}"
                                    })
                                    count += 1
                                    if count >= max_samples:
                                        break
                
                elif dataset_name == "empathetic_dialogues":
                    ds = load_dataset("empathetic_dialogues")
                    count = 0
                    for example in ds['train']:
                        if count >= max_samples:
                            break
                        prompt = example.get('prompt', '').strip()
                        utterance = example.get('utterance', '').strip()
                        if prompt and utterance and len(prompt) > 10 and len(utterance) > 10:
                            all_conversations.append({
                                "text": f"Human: {prompt}\nIona: {utterance}"
                            })
                            count += 1
                
                elif dataset_name == "blended_skill_talk":
                    ds = load_dataset("blended_skill_talk")
                    count = 0
                    for example in ds['train']:
                        if count >= max_samples:
                            break
                        prev_msg = example.get('previous_utterance', '').strip()
                        response = example.get('free_message', '').strip()
                        if prev_msg and response and len(prev_msg) > 5 and len(response) > 5:
                            all_conversations.append({
                                "text": f"Human: {prev_msg}\nIona: {response}"
                            })
                            count += 1
                            
            except Exception as e:
                print(f"Error loading {dataset_name}: {e}")
                continue
        
        print(f"Loaded {len(all_conversations)} conversations from HuggingFace datasets")
        return all_conversations
    
    def prepare_dataset(self):
        """Prepare the complete training dataset."""
        print("Creating conversational dataset...")
        custom_data = self.create_conversational_dataset()
        
        print("Loading HuggingFace datasets...")
        hf_data = self.load_huggingface_conversational_datasets()
        
        # Combine all data
        all_data = custom_data + hf_data
        
        print(f"Total training examples: {len(all_data)}")
        
        # Tokenize the data
        def tokenize_function(examples):
            return self.tokenizer(
                examples["text"], 
                truncation=True, 
                padding=True, 
                max_length=512
            )
        
        from datasets import Dataset
        dataset = Dataset.from_list(all_data)
        tokenized_dataset = dataset.map(tokenize_function, batched=True)
        
        return tokenized_dataset
    
    def train_improved_model(self, num_epochs=3, learning_rate=5e-5):
        """Train the improved Iona model."""
        if not self.load_model_and_tokenizer():
            return False
        
        # Prepare dataset
        train_dataset = self.prepare_dataset()
        
        # Set up training arguments
        training_args = TrainingArguments(
            output_dir=self.output_dir,
            overwrite_output_dir=True,
            num_train_epochs=num_epochs,
            per_device_train_batch_size=4,
            per_device_eval_batch_size=4,
            warmup_steps=100,
            logging_steps=50,
            save_steps=200,
            save_total_limit=3,
            prediction_loss_only=True,
            learning_rate=learning_rate,
            weight_decay=0.01,
            logging_dir=f"{self.output_dir}/logs",
            report_to=None,  # Disable wandb/tensorboard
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
            train_dataset=train_dataset,
            data_collator=data_collator,
        )
        
        print("Starting training...")
        trainer.train()
        
        # Save the final model
        print("Saving improved model...")
        trainer.save_model()
        self.tokenizer.save_pretrained(self.output_dir)
        
        # Save training info
        training_info = {
            "base_model": self.base_model_path,
            "training_date": datetime.now().isoformat(),
            "num_epochs": num_epochs,
            "learning_rate": learning_rate,
            "total_examples": len(train_dataset),
            "focus": "conversational_and_empathetic"
        }
        
        with open(f"{self.output_dir}/training_info.json", "w") as f:
            json.dump(training_info, f, indent=2)
        
        print(f"Training completed! Model saved to {self.output_dir}")
        return True

def main():
    """Main training function."""
    print("=" * 60)
    print("Improved Iona Trainer - Creating a More Conversational AI")
    print("=" * 60)
    
    # Initialize trainer
    trainer = ImprovedIonaTrainer()
    
    print("This will create an improved version of Iona focused on:")
    print("- Natural, engaging conversation")
    print("- Empathetic and supportive responses")
    print("- Intellectual and creative discussions")
    print("- Balanced personality traits")
    print()
    
    confirm = input("Do you want to proceed with training? (y/n): ").lower()
    if confirm != 'y':
        print("Training cancelled.")
        return
    
    # Start training
    success = trainer.train_improved_model()
    
    if success:
        print("\n" + "=" * 60)
        print("Training completed successfully!")
        print("Your improved Iona model is ready in: improved_iona_v3/")
        print("=" * 60)
    else:
        print("Training failed. Please check the logs for errors.")

if __name__ == "__main__":
    main()
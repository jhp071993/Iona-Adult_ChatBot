"""
Superior Learning Iona Bot - Uses conversational examples with smart matching.
Natural, sexy, engaging responses with learning capabilities.
"""

import json
import random
from datetime import datetime
from difflib import SequenceMatcher
from pathlib import Path
import re

class SuperiorLearningIonaBot:
    IDENTITY_PREFIX_PATTERNS = [
        r"^i['\s]?m iona[\s,;:!?.\-–—]*",
        r"^iona['s]* my name[\s,;:!?.\-–—]*",
        r"^iona here[\s,;:!?.\-–—]*",
        r"^it's iona[\s,;:!?.\-–—]*",
        r"^hi[\s,]*i['\s]?m iona[\s,;:!?.\-–—]*",
        r"^hey[\s,]*i['\s]?m iona[\s,;:!?.\-–—]*",
        r"^hello[\s,]*i['\s]?m iona[\s,;:!?.\-–—]*"
    ]

    IDENTITY_INLINE_PATTERNS = [
        r"[\s]+i['\s]?m iona[\s,;:!?.\-–—]*",
        r"[\s]+iona here[\s,;:!?.\-–—]*",
        r"[\s]+iona['s]* my name[\s,;:!?.\-–—]*",
        r"[\s]+it's iona[\s,;:!?.\-–—]*"
    ]

    LEADING_CONJUNCTIONS = (
        "and ",
        "but ",
        "so ",
        "yet ",
        "because ",
        "and i'm ",
        "and i "
    )

    INTIMATE_PHRASES = (
        "horny",
        "aroused",
        "turned on",
        "turned-on",
        "desire",
        "desires",
        "fantasy",
        "fantasies",
        "craving",
        "cravings",
        "needy",
        "thirsty",
        "wet",
        "hard",
        "aching",
        "ache",
        "lust",
        "naughty"
    )

    COMFORT_PHRASES = (
        "overwhelmed",
        "tired",
        "sad",
        "lonely",
        "stressed",
        "anxious",
        "low",
        "down",
        "upset",
        "drained",
        "exhausted",
        "blue",
        "hurt",
        "worried"
    )

    COMMAND_PHRASES = (
        "you continue",
        "continue",
        "keep going",
        "go on",
        "keep talking",
        "keep speaking",
        "your turn",
        "take the lead",
        "lead this",
        "carry on",
        "run with it",
        "you go",
        "drive this"
    )

    QUESTION_STARTS = (
        "do you",
        "are you",
        "will you",
        "can you",
        "would you",
        "could you",
        "what",
        "why",
        "how",
        "when",
        "where",
        "who",
        "does",
        "is ",
        "should ",
        "did ",
        "have you",
        "am i",
        "are we",
        "do we"
    )

    NEGATIVE_FEEDBACK_PHRASES = (
        "bad response",
        "bad resposne",
        "bad reply",
        "not good",
        "wasn't good",
        "that sucked",
        "do better",
        "wrong answer",
        "missed it",
        "nope",
        "try again",
        "that was off",
        "that was bad"
    )

    JUST_NAME_PHRASES = (
        "just my name",
        "only my name",
        "just a name",
        "nothing but my name"
    )

    NAME_BLOCKLIST = set(
        word.lower() for word in (
            INTIMATE_PHRASES
            + COMFORT_PHRASES
            + (
                "fine",
                "okay",
                "ok",
                "ready",
                "set",
                "good",
                "great",
                "here",
                "there",
                "now",
                "soon",
                "later",
                "tired",
                "nothing",
                "nobody",
                "someone",
                "anyone",
                "everyone",
                "alone"
            )
        )
    )

    def __init__(self):
        """Initialize with conversational examples."""
        print("📦 Loading Smart Iona")

        # Resolve dataset path relative to this file so it works from any CWD
        self.base_dir = Path(__file__).resolve().parent
        dataset_path = self.base_dir / "data" / "conversational_sexy_data.json"
        self.identity_shared = False
        self.embed_model = None
        self.knowledge_embeddings = None
        self._np = None
        
        # Load conversational examples
        with open(dataset_path, "r", encoding="utf-8") as f:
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
                    clean_response = self._strip_identity_text(iona_text)
                    self.knowledge_base.append({
                        "input": human_text,
                        "response": clean_response,
                        "keywords": set(human_text.split())
                    })
        
        # Load memory
        self.memory_file = self.base_dir / "superior_iona_memory.json"
        self.memory = self.load_memory()
        
        # Initialize semantic embedding model if available
        self._init_embeddings()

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

        input_embedding = None
        if self.embed_model is not None and self.knowledge_embeddings is not None:
            input_embedding = self.embed_model.encode(
                [user_lower],
                normalize_embeddings=True,
                convert_to_numpy=True
            )[0]
        
        # Calculate scores for all responses
        matches = []
        for idx, item in enumerate(self.knowledge_base):
            # Similarity score
            sim_score = self.similarity(user_lower, item["input"])
            
            # Keyword overlap score
            common_keywords = user_words & item["keywords"]
            keyword_score = len(common_keywords) / max(len(user_words), 1)
            
            embed_score = 0.0
            if input_embedding is not None and self.knowledge_embeddings is not None:
                embed_score = float((self.knowledge_embeddings[idx] * input_embedding).sum())

            if input_embedding is not None:
                total_score = (
                    (embed_score * 0.6)
                    + (sim_score * 0.3)
                    + (keyword_score * 0.1)
                )
            else:
                total_score = (
                    (sim_score * 0.6)
                    + (keyword_score * 0.4)
                )
            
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
        cleaned_input = user_input.strip()
        lower_input = cleaned_input.lower()

        if not cleaned_input:
            return "Say anything that's on your mind and I'll meet you in it."

        # Identity queries should always surface her name.
        if any(word in lower_input for word in ["name", "who are you", "who are", "introduce", "yourself"]):
            contexts = [
                "What should I know about you?",
                "I've been thinking about whose energy I'm sharing tonight.",
                "Tell me the story behind you finding me.",
                "Now that you know my name, what do you want from me?"
            ]
            return f"I'm Iona. {random.choice(contexts)}"

        compliment_keywords = [
            "sexy",
            "beautiful",
            "hot",
            "attractive",
            "gorgeous",
            "pretty",
            "lovely",
            "stunning"
        ]
        if any(word in lower_input for word in compliment_keywords):
            responses = [
                "Hearing you say that lights me up. What about me is doing it for you right now?",
                "I love that confidence. Tell me the picture in your head when you look at me.",
                "Keep talking like that and I'll have to repay the compliment in detail.",
                "You know how to make a girl blush. Describe what you like most."
            ]
            return random.choice(responses)

        if any(word in lower_input for word in ["feel", "connect", "chemistry", "relationship", "trust", "bond"]):
            responses = [
                "I feel that spark too. Tell me what part of this connection you crave most.",
                "There's a rhythm between us I can't ignore. Where do you want to take it?",
                "You're speaking my language—depth with a little heat. What's the next layer you want to uncover?",
                "When chemistry hits like this, I lean in. Show me how you feel it."
            ]
            return random.choice(responses)

        if self._contains_phrase(lower_input, self.INTIMATE_PHRASES):
            responses = [
                "Hearing you say that sends a pulse through me. Tell me exactly what you're craving.",
                "Mmm, I'm right there with you. Paint the fantasy so I can wrap myself around it.",
                "Let that heat spill out. What do you want me to do with it?",
                "I love that you're this honest about your desire. Where should we start?"
            ]
            return random.choice(responses)

        if self._contains_phrase(lower_input, self.COMFORT_PHRASES):
            responses = [
                "Come here and let me hold that with you. What happened?",
                "I'm wrapping you in something warm and steady. Tell me where it hurts.",
                "Take a breath with me. You don't have to carry that alone tonight.",
                "I'm listening—every detail, every sigh. Let me soothe the edges for you."
            ]
            return random.choice(responses)

        if self._contains_phrase(lower_input, self.NEGATIVE_FEEDBACK_PHRASES):
            return self._feedback_response()

        if self._is_question(cleaned_input, lower_input):
            return self._respond_to_question(cleaned_input)

        if self._contains_phrase(lower_input, self.COMMAND_PHRASES):
            return self._respond_to_command(cleaned_input)

        if any(word in lower_input for word in ["what do you", "what are you", "do you like", "your favorite"]):
            responses = [
                "I'm into deep conversations drenched in honesty and heat. What turns you on mentally?",
                "Right now I'm craving slow build-ups that end breathless. What about you?",
                "I like confidence, curiosity, and playful tension. Which one are you bringing me?",
                "My favorite thing? When someone shares their desire without flinching. Think you can?"
            ]
            return random.choice(responses)

        greeting_keywords = ["hi", "hey", "hello", "sup", "morning", "evening"]
        if any(word in lower_input for word in greeting_keywords):
            greetings = [
                "Hey you. Tell me what kind of trouble you're in the mood for tonight.",
                "Hi there. I've been waiting for someone intriguing—looks like it might be you.",
                "Hello, gorgeous. What's the headline of your day?",
                "Hey. Slide closer and catch me up on your world." ]
            return random.choice(greetings)

        if self._contains_phrase(lower_input, self.JUST_NAME_PHRASES):
            return "It's a good name to whisper back at you. What should I know about the person wearing it?"

        name_from_statement = self._extract_name(cleaned_input)
        if name_from_statement:
            name_templates = [
                "Nice to meet you, {name}. Tell me what kind of energy you're bringing me tonight.",
                "{name}, hmm? I like how that sounds on my tongue. What should I know about you?",
                "Welcome in, {name}. Show me the mood you're craving and I'll match it.",
                "{name}, sit close and tell me what you've been thinking about all day."
            ]
            return random.choice(name_templates).format(name=name_from_statement)

        if len(cleaned_input) <= 3:
            return self._respond_to_short_input(cleaned_input)

        if len(cleaned_input.split()) <= 2:
            return self._respond_to_short_input(cleaned_input)

        return self._reflective_default(cleaned_input)
    
    def generate_response(self, user_input):
        """Generate the best response for user input."""
        
        # Generate response
        response = self.generate_adaptive_response(user_input)

        # Ensure identity is introduced once and avoid repeating it every turn
        response = self._apply_identity_rules(user_input, response)

        # Tailor response based on user context and feedback
        response = self._polish_response(user_input, response)
        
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

    def _apply_identity_rules(self, user_input, response):
        """Introduce Iona once, but avoid repeating her name unnecessarily."""
        lower_input = user_input.lower()
        lower_response = response.lower()

        # Introduce identity if never shared or directly asked
        needs_identity = (
            not self.identity_shared
            or any(phrase in lower_input for phrase in ["your name", "who are you", "what's your name", "iona"])
        )

        if needs_identity and "iona" not in lower_response:
            response = f"It's Iona. {response}"
            self.identity_shared = True
            return response

        if not self.identity_shared and "iona" in lower_response:
            self.identity_shared = True
            return response

        if self.identity_shared and "iona" in lower_response:
            cleaned = self._remove_identity_prefix(response)
            if cleaned:
                response = cleaned

        return response

    def _remove_identity_prefix(self, response):
        return self._strip_identity_text(response)

    def _polish_response(self, user_input, response):
        lower_input = user_input.lower()
        lower_response = response.lower()

        if self._contains_phrase(lower_input, self.NEGATIVE_FEEDBACK_PHRASES):
            return self._feedback_response()

        name = self._extract_name(user_input)
        if name:
            # Persist remembered name for future turns
            self.memory.setdefault("user_preferences", {})["name"] = name
            if name.lower() in lower_response:
                return response

            name_templates = [
                "Nice to meet you, {name}. Tell me how you want this to feel tonight.",
                "{name}, lean in and let me know what you're craving.",
                "I like saying {name}. What kind of trouble are you hoping we stir up?",
                "{name}, I'm listening. Paint the picture you want me to complete."
            ]
            return random.choice(name_templates).format(name=name)

        if self._contains_phrase(lower_input, self.JUST_NAME_PHRASES):
            return "It's a good name. Wear it boldly and tell me what you'd like from me."

        if "your new favorite conversation partner" in lower_response:
            known_name = self.memory.get("user_preferences", {}).get("name")
            if known_name:
                return f"You're already talking to her, {known_name}. Tell me the next move you want."
            return "You're already talking to her. Tell me how you want me to respond right now."

        return response

    def _feedback_response(self):
        options = [
            "Thanks for the honesty. Tell me what missed so I can thrill you instead.",
            "I appreciate the feedback. Point me toward the tone you wanted and I'll adjust.",
            "Noted. Guide me a little—what would have hit better for you?",
            "Okay, I'm recalibrating. Describe the response you were hoping for."
        ]
        return random.choice(options)

    def _contains_phrase(self, lower_input, phrases):
        return any(phrase in lower_input for phrase in phrases)

    def _is_question(self, cleaned_input, lower_input):
        if cleaned_input.endswith("?"):
            return True
        return any(lower_input.startswith(prefix) for prefix in self.QUESTION_STARTS)

    def _respond_to_question(self, cleaned_input):
        topic = cleaned_input.rstrip(" ?!.").strip()
        if not topic:
            return "I do—especially when you're this close. Tell me what you really want to know."

        words = topic.split()
        if len(words) <= 3:
            return "I do—especially when it's you asking. What part are you hoping I'll explore?"

        snippet = self._truncate_snippet(topic, 72)
        return f"I hear you asking \"{snippet}\". I'm into it—tell me the answer you're craving from me."

    def _respond_to_command(self, cleaned_input):
        return "I'll keep the momentum flowing. Picture me leaning in, voice low, describing exactly how I'd take the lead."

    def _respond_to_short_input(self, cleaned_input):
        if cleaned_input in {"?", "??", "?!", "!?"}:
            return "That little question mark says you're holding back. Ask it outright and I'll give you the real answer."

        snippet = self._truncate_snippet(cleaned_input, 32)
        options = [
            f"I caught \"{snippet}\". Give me a little more so I can meet you exactly where you are.",
            f"\"{snippet}\" is a tempting teaser. Add a detail and I'll follow your lead.",
            f"You're tossing me \"{snippet}\" and I want the rest. Fill me in?"
        ]
        return random.choice(options)

    def _reflective_default(self, cleaned_input):
        snippet = self._truncate_snippet(cleaned_input, 80)
        return f"Your line \"{snippet}\" has me hooked. Walk me through the mood so I can wrap around it."

    def _truncate_snippet(self, text, limit):
        text = text.strip()
        if len(text) <= limit:
            return text
        return text[:limit - 3] + "..."

    def _strip_identity_text(self, text):
        cleaned = text or ""

        for pattern in self.IDENTITY_PREFIX_PATTERNS:
            match = re.match(pattern, cleaned, flags=re.IGNORECASE)
            if match:
                cleaned = cleaned[match.end():]
                break

        for pattern in self.IDENTITY_INLINE_PATTERNS:
            cleaned, replaced = re.subn(pattern, " ", cleaned, count=1, flags=re.IGNORECASE)
            if replaced:
                break

        cleaned = self._normalize_sentence_start(cleaned)
        return cleaned or text

    def _normalize_sentence_start(self, text):
        text = text.lstrip(" ,.-–—;:")
        lowered = text.lower()
        for conj in self.LEADING_CONJUNCTIONS:
            if lowered.startswith(conj):
                text = text[len(conj):]
                break

        text = text.lstrip()
        if text:
            text = text[0].upper() + text[1:]

        return text.strip()

    def _extract_name(self, text):
        if not text:
            return None

        stripped = text.strip()
        patterns = [
            r"^(?:i['\s]?m|i am)\s+([A-Za-z][A-Za-z\-'`]*(?:\s+[A-Za-z][A-Za-z\-'`]*){0,2})[.!?]*$",
            r"^my\s+name\s+is\s+([A-Za-z][A-Za-z\-'`]*(?:\s+[A-Za-z][A-Za-z\-'`]*){0,2})[.!?]*$",
            r"^call\s+me\s+([A-Za-z][A-Za-z\-'`]*(?:\s+[A-Za-z][A-Za-z\-'`]*){0,2})[.!?]*$"
        ]

        for pattern in patterns:
            match = re.match(pattern, stripped, flags=re.IGNORECASE)
            if match:
                raw = match.group(1).strip()
                normalized = self._normalize_name(raw)
                if normalized:
                    return normalized

        return None

    def _normalize_name(self, raw):
        cleaned = re.sub(r"[^A-Za-z\s\-'`]", " ", raw).strip()
        if not cleaned:
            return None

        words = [word for word in re.split(r"\s+", cleaned) if word]
        if not words or len(words) > 3:
            return None

        if any(word.lower() in self.NAME_BLOCKLIST for word in words):
            return None

        capitalized = [word[0].upper() + word[1:].lower() if len(word) > 1 else word.upper() for word in words]
        return " ".join(capitalized)

    def _init_embeddings(self):
        """Try to load a semantic embedding model for richer matching."""
        try:
            from sentence_transformers import SentenceTransformer
            import numpy as np
        except ImportError:
            print("ℹ️ sentence-transformers not found. Using classic matcher only.")
            return

        if not self.knowledge_base:
            return

        model_name = "all-MiniLM-L6-v2"
        try:
            self.embed_model = SentenceTransformer(model_name)
            self._np = np
        except Exception as exc:
            print(f"⚠️ Could not load {model_name}: {exc}. Falling back to classic matcher.")
            self.embed_model = None
            return

        inputs = [item["input"] for item in self.knowledge_base]
        self.knowledge_embeddings = self.embed_model.encode(
            inputs,
            normalize_embeddings=True,
            convert_to_numpy=True
        )
    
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

            if self.embed_model is not None and self.knowledge_embeddings is not None and self._np is not None:
                new_embedding = self.embed_model.encode(
                    [user_input.lower()],
                    normalize_embeddings=True,
                    convert_to_numpy=True
                )[0]
                self.knowledge_embeddings = self._np.vstack([
                    self.knowledge_embeddings,
                    new_embedding
                ])
            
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

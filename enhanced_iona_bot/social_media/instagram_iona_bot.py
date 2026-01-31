"""
Instagram Bot for Iona
Responds to DMs and comments with Iona's sexy personality.
"""

import os
import sys
import time
from datetime import datetime
from dotenv import load_dotenv
import json
import logging
from pathlib import Path
from instagrapi import Client
from instagrapi.exceptions import LoginRequired, ChallengeRequired

# Add parent directory to path to import Iona
sys.path.append(str(Path(__file__).parent.parent))
from superior_learning_iona import SuperiorLearningIonaBot

# Load environment variables
load_dotenv()

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/instagram_bot.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger('InstagramIonaBot')

class InstagramIonaBot:
    """Iona chatbot for Instagram platform."""
    
    def __init__(self):
        """Initialize Instagram bot with Iona."""
        logger.info("🚀 Initializing Instagram Iona Bot...")
        
        # Initialize Iona
        self.iona = SuperiorLearningIonaBot()
        
        # Instagram credentials
        self.username = os.getenv('INSTAGRAM_USERNAME')
        self.password = os.getenv('INSTAGRAM_PASSWORD')
        self.session_file = os.getenv('INSTAGRAM_SESSION_FILE', 'instagram_session.json')
        
        if not self.username or not self.password:
            raise ValueError("❌ Missing Instagram credentials in .env file")
        
        # Initialize Instagram client
        self.client = Client()
        self.client.delay_range = [1, 3]  # Random delay between requests
        
        # Login
        self.login()
        
        # Conversation tracking
        self.conversation_file = 'instagram_conversations.json'
        self.conversations = self.load_conversations()
        self.processed_messages = set()
        self.processed_comments = set()
        
        # Rate limiting
        self.responses_this_hour = 0
        self.hour_start = datetime.now()
        self.max_responses_per_hour = 20  # Lower for Instagram
        
        # Configuration
        self.check_interval = 90  # Check every 90 seconds (Instagram is stricter)
        self.response_delay = (3, 7)  # Longer delay for Instagram
        
        logger.info(f"✅ Instagram bot initialized as @{self.username}")
    
    def login(self):
        """Login to Instagram with session persistence."""
        try:
            # Try to load existing session
            if os.path.exists(self.session_file):
                logger.info("📂 Loading existing session...")
                self.client.load_settings(self.session_file)
                self.client.login(self.username, self.password)
                
                # Check if session is valid
                try:
                    self.client.get_timeline_feed()
                    logger.info("✅ Session is valid")
                    return
                except LoginRequired:
                    logger.warning("⚠️ Session expired, logging in again...")
            
            # Fresh login
            logger.info("🔐 Logging in to Instagram...")
            self.client.login(self.username, self.password)
            
            # Save session
            self.client.dump_settings(self.session_file)
            logger.info("✅ Logged in successfully, session saved")
            
        except ChallengeRequired as e:
            logger.error("❌ Instagram requires verification (CAPTCHA or SMS)")
            logger.error("Please login manually once to verify, then restart the bot")
            raise
        except Exception as e:
            logger.error(f"❌ Login failed: {e}")
            raise
    
    def load_conversations(self):
        """Load conversation history."""
        try:
            if os.path.exists(self.conversation_file):
                with open(self.conversation_file, 'r') as f:
                    return json.load(f)
        except Exception as e:
            logger.error(f"Error loading conversations: {e}")
        return {}
    
    def save_conversations(self):
        """Save conversation history."""
        try:
            with open(self.conversation_file, 'w') as f:
                json.dump(self.conversations, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving conversations: {e}")
    
    def check_rate_limit(self):
        """Check if we've hit rate limit."""
        now = datetime.now()
        if (now - self.hour_start).total_seconds() > 3600:
            # Reset counter every hour
            self.responses_this_hour = 0
            self.hour_start = now
        
        if self.responses_this_hour >= self.max_responses_per_hour:
            logger.warning(f"⚠️ Rate limit reached: {self.responses_this_hour}/{self.max_responses_per_hour}")
            return False
        return True
    
    def generate_response(self, user_message, user_name):
        """Generate Iona's response to a message."""
        # Add context about Instagram
        context = f"{user_name} on Instagram says: {user_message}"
        response = self.iona.generate_response(context)
        
        # Instagram has no hard character limit but keep it reasonable
        if len(response) > 500:
            sentences = response.split('.')
            response = '.'.join(sentences[:2]) + '.'
        
        return response
    
    def respond_to_dms(self):
        """Check and respond to direct messages."""
        try:
            # Get pending direct message threads
            threads = self.client.direct_threads(amount=20)
            
            if not threads:
                return
            
            logger.info(f"📨 Checking {len(threads)} DM threads")
            
            for thread in threads:
                if not self.check_rate_limit():
                    logger.warning("⏸️ Pausing DMs due to rate limit")
                    break
                
                try:
                    # Get messages from thread
                    messages = thread.messages
                    
                    for message in reversed(messages):  # Process oldest first
                        # Skip if already processed
                        if message.id in self.processed_messages:
                            continue
                        
                        # Skip messages sent by the bot
                        if message.user_id == self.client.user_id:
                            self.processed_messages.add(message.id)
                            continue
                        
                        # Only respond to text messages
                        if message.item_type != 'text':
                            self.processed_messages.add(message.id)
                            continue
                        
                        if not self.check_rate_limit():
                            break
                        
                        # Get sender info
                        sender = message.user_id
                        sender_info = self.client.user_info(sender)
                        sender_name = sender_info.username
                        message_text = message.text
                        
                        logger.info(f"💌 DM from @{sender_name}: {message_text}")
                        
                        # Generate response
                        response = self.generate_response(message_text, sender_name)
                        
                        # Add natural delay
                        delay = time.uniform(*self.response_delay)
                        time.sleep(delay)
                        
                        # Send DM response
                        self.client.direct_send(response, thread_ids=[thread.id])
                        
                        logger.info(f"💋 Iona DM replied: {response}")
                        
                        # Update tracking
                        self.responses_this_hour += 1
                        self.processed_messages.add(message.id)
                        
                        # Save conversation
                        conv_key = f"dm_{message.id}"
                        self.conversations[conv_key] = {
                            'user': sender_name,
                            'message': message_text,
                            'response': response,
                            'timestamp': datetime.now().isoformat()
                        }
                        
                except Exception as e:
                    logger.error(f"Error processing thread: {e}")
                    continue
            
            self.save_conversations()
            
        except Exception as e:
            logger.error(f"Error checking DMs: {e}")
    
    def respond_to_comments(self):
        """Check and respond to comments on recent posts."""
        try:
            # Get recent posts
            user_id = self.client.user_id_from_username(self.username)
            medias = self.client.user_medias(user_id, amount=5)  # Check last 5 posts
            
            if not medias:
                return
            
            logger.info(f"📝 Checking comments on {len(medias)} recent posts")
            
            for media in medias:
                if not self.check_rate_limit():
                    logger.warning("⏸️ Pausing comments due to rate limit")
                    break
                
                try:
                    # Get comments
                    comments = self.client.media_comments(media.id, amount=20)
                    
                    for comment in reversed(comments):  # Process oldest first
                        # Skip if already processed
                        if comment.pk in self.processed_comments:
                            continue
                        
                        # Skip own comments
                        if comment.user.pk == self.client.user_id:
                            self.processed_comments.add(comment.pk)
                            continue
                        
                        if not self.check_rate_limit():
                            break
                        
                        commenter_name = comment.user.username
                        comment_text = comment.text
                        
                        # Only respond if mentioned or it's a question
                        if f'@{self.username}' not in comment_text and '?' not in comment_text:
                            self.processed_comments.add(comment.pk)
                            continue
                        
                        logger.info(f"💬 Comment from @{commenter_name}: {comment_text}")
                        
                        # Generate response
                        response = self.generate_response(comment_text, commenter_name)
                        
                        # Add natural delay
                        delay = time.uniform(*self.response_delay)
                        time.sleep(delay)
                        
                        # Reply to comment
                        reply_text = f"@{commenter_name} {response}"
                        self.client.media_comment(media.id, reply_text)
                        
                        logger.info(f"💋 Iona replied to comment: {response}")
                        
                        # Update tracking
                        self.responses_this_hour += 1
                        self.processed_comments.add(comment.pk)
                        
                        # Save conversation
                        conv_key = f"comment_{comment.pk}"
                        self.conversations[conv_key] = {
                            'user': commenter_name,
                            'message': comment_text,
                            'response': response,
                            'timestamp': datetime.now().isoformat()
                        }
                        
                except Exception as e:
                    logger.error(f"Error processing comments: {e}")
                    continue
            
            self.save_conversations()
            
        except Exception as e:
            logger.error(f"Error checking comments: {e}")
    
    def run(self):
        """Main bot loop."""
        logger.info("=" * 60)
        logger.info("🚀 Instagram Iona Bot Started!")
        logger.info(f"👤 Running as: @{self.username}")
        logger.info(f"⏰ Check interval: {self.check_interval} seconds")
        logger.info(f"📊 Rate limit: {self.max_responses_per_hour} responses/hour")
        logger.info("=" * 60)
        
        try:
            while True:
                logger.info("\n🔍 Checking for new messages and comments...")
                
                # Check DMs
                self.respond_to_dms()
                
                # Check comments
                self.respond_to_comments()
                
                # Wait before next check
                logger.info(f"💤 Sleeping for {self.check_interval} seconds...")
                time.sleep(self.check_interval)
                
        except KeyboardInterrupt:
            logger.info("\n👋 Bot stopped by user")
        except Exception as e:
            logger.error(f"❌ Fatal error: {e}")
            raise

def main():
    """Main entry point."""
    # Create logs directory if it doesn't exist
    os.makedirs('logs', exist_ok=True)
    
    try:
        bot = InstagramIonaBot()
        bot.run()
    except Exception as e:
        logger.error(f"Failed to start bot: {e}")
        raise

if __name__ == "__main__":
    main()

"""
Twitter/X Bot for Iona
Responds to mentions, DMs, and replies with Iona's sexy personality.
"""

import os
import sys
import time
import tweepy
from datetime import datetime
from dotenv import load_dotenv
import json
import logging
from pathlib import Path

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
        logging.FileHandler('logs/twitter_bot.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger('TwitterIonaBot')

class TwitterIonaBot:
    """Iona chatbot for Twitter/X platform."""
    
    def __init__(self):
        """Initialize Twitter bot with Iona."""
        logger.info("🚀 Initializing Twitter Iona Bot...")
        
        # Initialize Iona
        self.iona = SuperiorLearningIonaBot()
        
        # Twitter API credentials
        self.api_key = os.getenv('TWITTER_API_KEY')
        self.api_secret = os.getenv('TWITTER_API_SECRET')
        self.access_token = os.getenv('TWITTER_ACCESS_TOKEN')
        self.access_token_secret = os.getenv('TWITTER_ACCESS_TOKEN_SECRET')
        self.bearer_token = os.getenv('TWITTER_BEARER_TOKEN')
        
        if not all([self.api_key, self.api_secret, self.access_token, self.access_token_secret]):
            raise ValueError("❌ Missing Twitter API credentials in .env file")
        
        # Setup Twitter API v2
        self.client = tweepy.Client(
            bearer_token=self.bearer_token,
            consumer_key=self.api_key,
            consumer_secret=self.api_secret,
            access_token=self.access_token,
            access_token_secret=self.access_token_secret,
            wait_on_rate_limit=True
        )
        
        # Setup API v1.1 for additional features
        auth = tweepy.OAuth1UserHandler(
            self.api_key, self.api_secret,
            self.access_token, self.access_token_secret
        )
        self.api = tweepy.API(auth, wait_on_rate_limit=True)
        
        # Get bot's own user ID
        self.me = self.api.verify_credentials()
        self.my_id = self.me.id
        self.username = self.me.screen_name
        
        # Conversation tracking
        self.conversation_file = 'twitter_conversations.json'
        self.conversations = self.load_conversations()
        self.last_mention_id = None
        self.last_dm_id = None
        
        # Rate limiting
        self.responses_this_hour = 0
        self.hour_start = datetime.now()
        self.max_responses_per_hour = 30
        
        # Configuration
        self.check_interval = 60  # Check every 60 seconds
        self.response_delay = (2, 5)  # Random delay between 2-5 seconds
        
        logger.info(f"✅ Twitter bot initialized as @{self.username}")
        logger.info(f"📝 Bot ID: {self.my_id}")
    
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
        # Add context about Twitter
        context = f"{user_name} on Twitter says: {user_message}"
        response = self.iona.generate_response(context)
        
        # Twitter character limit - keep responses under 280 chars
        if len(response) > 270:
            # Try to cut at sentence boundary
            sentences = response.split('.')
            response = sentences[0] + '.'
            if len(response) > 270:
                response = response[:267] + '...'
        
        return response
    
    def respond_to_mentions(self):
        """Check and respond to mentions."""
        try:
            # Get mentions
            mentions = self.client.get_users_mentions(
                id=self.my_id,
                since_id=self.last_mention_id,
                max_results=10,
                expansions=['author_id'],
                tweet_fields=['conversation_id', 'created_at']
            )
            
            if not mentions.data:
                return
            
            logger.info(f"📨 Found {len(mentions.data)} new mentions")
            
            for tweet in reversed(mentions.data):  # Process oldest first
                if not self.check_rate_limit():
                    logger.warning("⏸️ Pausing due to rate limit")
                    break
                
                try:
                    # Get author info
                    author = next((u for u in mentions.includes['users'] if u.id == tweet.author_id), None)
                    if not author:
                        continue
                    
                    author_name = author.username
                    tweet_text = tweet.text.replace(f'@{self.username}', '').strip()
                    
                    logger.info(f"💬 @{author_name}: {tweet_text}")
                    
                    # Generate response
                    response = self.generate_response(tweet_text, author_name)
                    
                    # Add natural delay
                    delay = time.uniform(*self.response_delay)
                    time.sleep(delay)
                    
                    # Reply to tweet
                    reply_text = f"@{author_name} {response}"
                    self.client.create_tweet(
                        text=reply_text,
                        in_reply_to_tweet_id=tweet.id
                    )
                    
                    logger.info(f"💋 Iona replied: {response}")
                    
                    # Update tracking
                    self.responses_this_hour += 1
                    self.last_mention_id = tweet.id
                    
                    # Save conversation
                    conv_key = f"mention_{tweet.id}"
                    self.conversations[conv_key] = {
                        'user': author_name,
                        'message': tweet_text,
                        'response': response,
                        'timestamp': datetime.now().isoformat()
                    }
                    
                except Exception as e:
                    logger.error(f"Error responding to mention: {e}")
                    continue
            
            self.save_conversations()
            
        except Exception as e:
            logger.error(f"Error checking mentions: {e}")
    
    def respond_to_dms(self):
        """Check and respond to direct messages."""
        try:
            # Note: DM API requires elevated access
            # Get direct messages using API v1.1
            dms = self.api.get_direct_messages(count=20)
            
            if not dms:
                return
            
            logger.info(f"📨 Found {len(dms)} DMs to check")
            
            for dm in reversed(dms):  # Process oldest first
                # Skip if already processed
                if self.last_dm_id and dm.id <= self.last_dm_id:
                    continue
                
                # Skip messages sent by the bot
                if dm.message_create['sender_id'] == str(self.my_id):
                    self.last_dm_id = dm.id
                    continue
                
                if not self.check_rate_limit():
                    logger.warning("⏸️ Pausing DMs due to rate limit")
                    break
                
                try:
                    sender_id = dm.message_create['sender_id']
                    message_text = dm.message_create['message_data']['text']
                    
                    # Get sender info
                    sender = self.api.get_user(user_id=sender_id)
                    sender_name = sender.screen_name
                    
                    logger.info(f"💌 DM from @{sender_name}: {message_text}")
                    
                    # Generate response
                    response = self.generate_response(message_text, sender_name)
                    
                    # Add natural delay
                    delay = time.uniform(*self.response_delay)
                    time.sleep(delay)
                    
                    # Send DM response
                    self.api.send_direct_message(
                        recipient_id=sender_id,
                        text=response
                    )
                    
                    logger.info(f"💋 Iona DM replied: {response}")
                    
                    # Update tracking
                    self.responses_this_hour += 1
                    self.last_dm_id = dm.id
                    
                    # Save conversation
                    conv_key = f"dm_{dm.id}"
                    self.conversations[conv_key] = {
                        'user': sender_name,
                        'message': message_text,
                        'response': response,
                        'timestamp': datetime.now().isoformat()
                    }
                    
                except Exception as e:
                    logger.error(f"Error responding to DM: {e}")
                    continue
            
            self.save_conversations()
            
        except tweepy.TweepyException as e:
            if '403' in str(e):
                logger.warning("⚠️ DM access requires elevated API access. Skipping DMs.")
            else:
                logger.error(f"Error checking DMs: {e}")
        except Exception as e:
            logger.error(f"Error in DM handler: {e}")
    
    def run(self):
        """Main bot loop."""
        logger.info("=" * 60)
        logger.info("🚀 Twitter Iona Bot Started!")
        logger.info(f"👤 Running as: @{self.username}")
        logger.info(f"⏰ Check interval: {self.check_interval} seconds")
        logger.info(f"📊 Rate limit: {self.max_responses_per_hour} responses/hour")
        logger.info("=" * 60)
        
        try:
            while True:
                logger.info("\n🔍 Checking for new messages...")
                
                # Check mentions
                self.respond_to_mentions()
                
                # Check DMs (if elevated access available)
                self.respond_to_dms()
                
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
        bot = TwitterIonaBot()
        bot.run()
    except Exception as e:
        logger.error(f"Failed to start bot: {e}")
        raise

if __name__ == "__main__":
    main()

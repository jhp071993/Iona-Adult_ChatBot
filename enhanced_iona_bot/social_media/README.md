# 🚀 Social Media Deployment Guide for Iona

This guide will help you deploy Iona's chatbot to Twitter and Instagram.

## 📋 Prerequisites

### Twitter/X API Requirements:
1. **Twitter Developer Account** - Apply at https://developer.twitter.com
2. **Elevated Access** (for DM automation)
3. **API Keys:**
   - API Key (Consumer Key)
   - API Secret Key (Consumer Secret)
   - Access Token
   - Access Token Secret
   - Bearer Token

### Instagram API Requirements:
1. **Facebook Developer Account** - https://developers.facebook.com
2. **Instagram Business/Creator Account**
3. **Facebook Page** connected to Instagram
4. **API Credentials:**
   - App ID
   - App Secret
   - Page Access Token
   - Instagram Account ID

### Python Packages:
```bash
pip install tweepy instagrapi python-dotenv schedule
```

## 🎯 Quick Start

### 1. Configure API Keys

Create a `.env` file in the `social_media/` folder:

```env
# Twitter/X API Credentials
TWITTER_API_KEY=your_api_key_here
TWITTER_API_SECRET=your_api_secret_here
TWITTER_ACCESS_TOKEN=your_access_token_here
TWITTER_ACCESS_TOKEN_SECRET=your_access_token_secret_here
TWITTER_BEARER_TOKEN=your_bearer_token_here

# Instagram API Credentials
INSTAGRAM_USERNAME=your_instagram_username
INSTAGRAM_PASSWORD=your_instagram_password
INSTAGRAM_SESSION_FILE=instagram_session.json

# Or use Facebook Graph API
FACEBOOK_PAGE_ID=your_page_id
FACEBOOK_ACCESS_TOKEN=your_page_access_token
INSTAGRAM_ACCOUNT_ID=your_instagram_business_id
```

### 2. Run Twitter Bot

```bash
cd social_media
python twitter_iona_bot.py
```

### 3. Run Instagram Bot

```bash
cd social_media
python instagram_iona_bot.py
```

### 4. Run Both (Unified Bot)

```bash
cd social_media
python unified_social_bot.py
```

## 📱 Features

### Twitter Bot (`twitter_iona_bot.py`)
✅ Responds to mentions automatically
✅ Replies to DMs with Iona's personality
✅ Handles replies to your tweets
✅ Rate limit handling
✅ Natural conversation flow
✅ Memory of conversations

### Instagram Bot (`instagram_iona_bot.py`)
✅ Responds to DMs automatically
✅ Replies to comments on posts
✅ Story reply handling
✅ Rate limit handling
✅ Natural conversation flow
✅ Memory of conversations

### Unified Bot (`unified_social_bot.py`)
✅ Manages both platforms simultaneously
✅ Shared conversation memory
✅ Coordinated rate limiting
✅ Central logging
✅ Easy on/off switching

## ⚙️ Configuration

### Customization Options

Edit the bot files to customize:

1. **Response Frequency**
   - `CHECK_INTERVAL` - How often to check for new messages (default: 60 seconds)
   - `MAX_RESPONSES_PER_HOUR` - Rate limiting (default: 30)

2. **Conversation Settings**
   - `MAX_CONVERSATION_HISTORY` - How many messages to remember (default: 50)
   - `RESPONSE_DELAY` - Delay before responding for natural feel (default: 2-5 seconds)

3. **Content Filters**
   - `BLOCKED_WORDS` - Words to ignore/filter
   - `ALLOWED_USERS` - Whitelist specific users
   - `BLOCKED_USERS` - Blacklist specific users

### Safety Features

Each bot includes:
- ✅ Rate limiting to avoid API bans
- ✅ Content filtering for inappropriate requests
- ✅ Error handling and retry logic
- ✅ Logging for monitoring
- ✅ Graceful shutdown

## 🛠️ Deployment Options

### Option 1: Local Machine
Run the bots on your computer:
```bash
python unified_social_bot.py
```
**Pros:** Easy to set up, free
**Cons:** Must keep computer running

### Option 2: Cloud Server (Recommended)
Deploy to a cloud server for 24/7 operation:

**Popular Options:**
- **Heroku** - Free tier available
- **Railway** - Free tier available
- **AWS EC2** - Free tier for 1 year
- **DigitalOcean** - $5/month
- **Google Cloud** - Free tier available

**Deployment Steps:**
1. Push code to GitHub
2. Connect cloud platform to repo
3. Set environment variables
4. Deploy and start bot

### Option 3: Docker Container
```bash
# Build container
docker build -t iona-social-bot .

# Run container
docker run -d --env-file .env iona-social-bot
```

## 📊 Monitoring

### View Logs
```bash
# Twitter logs
tail -f logs/twitter_bot.log

# Instagram logs
tail -f logs/instagram_bot.log

# Unified logs
tail -f logs/unified_bot.log
```

### Check Status
The bots will display:
- ✅ Connection status
- 📨 Messages received
- 💬 Responses sent
- ⚠️ Errors/warnings
- 📊 Rate limit status

## 🔒 Security Best Practices

1. **Never commit .env file** - Add to .gitignore
2. **Use environment variables** for production
3. **Rotate API keys** regularly
4. **Enable 2FA** on social accounts
5. **Monitor unusual activity**
6. **Use read-only tokens** where possible
7. **Limit API permissions** to only what's needed

## ⚠️ Important Notes

### Twitter/X Policy
- ✅ Must comply with Twitter Developer Agreement
- ✅ Cannot spam or send unsolicited messages
- ✅ Must respect rate limits
- ✅ Should identify as a bot in bio

### Instagram Policy
- ✅ Must comply with Instagram Platform Policy
- ✅ Cannot automate likes/follows excessively
- ✅ Must respect rate limits
- ✅ Should avoid appearing as spam

### Content Guidelines
- ✅ Appropriate responses only
- ✅ No harassment or hate speech
- ✅ Respect user privacy
- ✅ Allow users to opt-out

## 🐛 Troubleshooting

### Common Issues

**Twitter Bot Not Responding:**
- Check API credentials in .env
- Verify elevated access approved
- Check rate limits in dashboard
- Review logs for errors

**Instagram Bot Not Working:**
- Verify Instagram account is Business/Creator
- Check username/password correct
- May need to verify login (check email)
- Instagram may require CAPTCHA (use session file)

**Rate Limit Errors:**
- Increase CHECK_INTERVAL
- Decrease MAX_RESPONSES_PER_HOUR
- Wait for rate limit reset

**Authentication Errors:**
- Regenerate API tokens
- Check .env file format
- Verify no extra spaces in credentials

## 📞 Support

For issues or questions:
1. Check logs in `logs/` folder
2. Review error messages
3. Consult API documentation:
   - Twitter: https://developer.twitter.com/en/docs
   - Instagram: https://developers.facebook.com/docs/instagram

## 🎉 Next Steps

After deployment:
1. Test with a few messages
2. Monitor logs for 24 hours
3. Adjust rate limits as needed
4. Add more conversation examples
5. Customize responses for your audience

---

**Status:** Ready for Deployment
**Estimated Setup Time:** 30-60 minutes
**Recommended:** Start with Twitter (easier setup)

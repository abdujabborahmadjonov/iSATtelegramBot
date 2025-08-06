import os

# Bot configuration
BOT_TOKEN = "8246995526:AAGUCdWdMj8H76vwsSdFVpNb9u9UeTNRsTM"
BOT_USERNAME = "isat800bot"
ADMIN_USER_ID = "6496829456"  # Changed to user ID for more reliable admin checking

# Referral settings
REQUIRED_REFERRALS = 5
PRIVATE_CHANNEL_LINK = "https://t.me/+SAT_IELTS_REWARD_LINK"  # SAT IELTS private channel link - to be updated with actual link

# Mandatory channel settings
MANDATORY_CHANNEL_ID = "@isat800"  # Channel username or ID
MANDATORY_CHANNEL_LINK = "https://t.me/isat800"

# Database file
DATABASE_FILE = "referral_data.json"

# Messages
WELCOME_MESSAGE = """
🎉 Welcome to the Referral Bot!

Your unique referral link:
https://t.me/{bot_username}?start={user_id}

Share this link with friends to earn rewards!
You need {required} successful referrals to get access to our private channel.

Current referrals: {current}/{required}
"""

REFERRAL_SUCCESS_MESSAGE = """
🎉 Great! You've successfully referred a new user!

Current referrals: {current}/{required}
{remaining} more referrals needed for private channel access!
"""

REWARD_MESSAGE = """
🎊 Congratulations! You've reached {required} referrals!

Here's your private channel invite link:
{channel_link}

Thank you for helping us grow! 🚀
"""

ALREADY_REFERRED_MESSAGE = """
❌ This user has already been referred or is trying to refer themselves.
"""

INVITED_BY_MESSAGE = """
🎉 Welcome! You were invited by someone to join our referral bot!

You're now part of our community. Start sharing your own referral link to earn rewards!
"""

REFERRAL_NOTIFICATION = """
🎉 Great news! Someone just joined using your referral link!

Total referrals: {current}/{required}
{remaining_text}

Keep sharing your link to reach the goal! 🚀
"""

MANDATORY_CHANNEL_MESSAGE = """
📢 Please join our main channel first!

To use this bot, you must subscribe to our channel:
👉 {channel_link}

After joining, send /start again to continue.
"""

NOT_SUBSCRIBED_MESSAGE = """
❌ You must join our channel to use this bot!

Please join: {channel_link}
Then send /start again.
"""

PROGRESS_MESSAGE = """
📊 Your Referral Progress:

Current referrals: {current}/{required}
Remaining: {remaining}

Your referral link:
https://t.me/{bot_username}?start={user_id}

Keep sharing to unlock exclusive access! 🔥
"""

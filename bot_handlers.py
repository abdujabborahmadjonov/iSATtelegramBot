import logging
from telegram import Update
from telegram.ext import ContextTypes
from database import db
from config import *

# Set up logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /start command with optional referral parameter"""
    if not update or not update.effective_user or not update.message:
        return
        
    user = update.effective_user
    user_id = str(user.id)
    
    logger.info(f"Start command from user {user_id}, args: {context.args}")
    
    # Check if user is admin requesting database clear
    if user.username == ADMIN_USERNAME and context.args and context.args[0] == "clear_db":
        db.clear_database()
        await update.message.reply_text("✅ Database cleared successfully!")
        return
    
    # Parse referral parameter
    referrer_id = None
    if context.args:
        try:
            referrer_id = str(context.args[0])
            logger.info(f"Referral detected: {user_id} referred by {referrer_id}")
        except (ValueError, IndexError):
            referrer_id = None
    
    # Check if user already exists
    if db.user_exists(user_id):
        logger.info(f"Existing user {user_id} accessing bot")
        # Existing user - show progress (don't process referral again)
        current_referrals = db.get_referral_count(user_id)
        remaining = max(0, REQUIRED_REFERRALS - current_referrals)
        
        if db.is_user_rewarded(user_id):
            message = f"🎊 You've already unlocked the private channel!\n\nYour referrals: {current_referrals}/{REQUIRED_REFERRALS}\n\nPrivate channel: {PRIVATE_CHANNEL_LINK}"
        else:
            message = PROGRESS_MESSAGE.format(
                current=current_referrals,
                required=REQUIRED_REFERRALS,
                remaining=remaining,
                bot_username=BOT_USERNAME,
                user_id=user_id
            )
        
        await update.message.reply_text(message)
        return
    
    # New user - attempt to add with referral
    logger.info(f"Adding new user {user_id} with referrer {referrer_id}")
    success = db.add_user(user_id, referrer_id)
    logger.info(f"Add user result: {success}")
    
    if not success and referrer_id:
        # Failed to add with referral (self-referral or invalid referrer)
        logger.warning(f"Failed to add user {user_id} with referrer {referrer_id}")
        await update.message.reply_text(ALREADY_REFERRED_MESSAGE)
        # Still add the user without referral
        db.add_user(user_id, None)
    
    # Welcome new user
    current_referrals = db.get_referral_count(user_id)
    message = WELCOME_MESSAGE.format(
        bot_username=BOT_USERNAME,
        user_id=user_id,
        required=REQUIRED_REFERRALS,
        current=current_referrals
    )
    
    await update.message.reply_text(message)
    
    # If this was a successful referral, notify the referrer
    if referrer_id and success:
        referrer_referrals = db.get_referral_count(referrer_id)
        logger.info(f"Successful referral! Referrer {referrer_id} now has {referrer_referrals} referrals")
        
        if referrer_referrals >= REQUIRED_REFERRALS and not db.is_user_rewarded(referrer_id):
            # Referrer reached the goal!
            db.mark_user_rewarded(referrer_id)
            reward_msg = REWARD_MESSAGE.format(
                required=REQUIRED_REFERRALS,
                channel_link=PRIVATE_CHANNEL_LINK
            )
            try:
                await context.bot.send_message(chat_id=referrer_id, text=reward_msg)
                logger.info(f"Sent reward message to {referrer_id}")
            except Exception as e:
                logger.error(f"Failed to send reward message to {referrer_id}: {e}")
        else:
            # Notify referrer of successful referral
            remaining = max(0, REQUIRED_REFERRALS - referrer_referrals)
            success_msg = REFERRAL_SUCCESS_MESSAGE.format(
                current=referrer_referrals,
                required=REQUIRED_REFERRALS,
                remaining=remaining
            )
            try:
                await context.bot.send_message(chat_id=referrer_id, text=success_msg)
                logger.info(f"Sent referral success message to {referrer_id}")
            except Exception as e:
                logger.error(f"Failed to send referral success message to {referrer_id}: {e}")

async def progress_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show user's referral progress"""
    if not update or not update.effective_user or not update.message:
        return
        
    user = update.effective_user
    user_id = str(user.id)
    
    if not db.user_exists(user_id):
        await update.message.reply_text("❌ You need to /start the bot first!")
        return
    
    current_referrals = db.get_referral_count(user_id)
    remaining = max(0, REQUIRED_REFERRALS - current_referrals)
    
    if db.is_user_rewarded(user_id):
        message = f"🎊 You've already unlocked the private channel!\n\nYour referrals: {current_referrals}/{REQUIRED_REFERRALS}\n\nPrivate channel: {PRIVATE_CHANNEL_LINK}"
    else:
        message = PROGRESS_MESSAGE.format(
            current=current_referrals,
            required=REQUIRED_REFERRALS,
            remaining=remaining,
            bot_username=BOT_USERNAME,
            user_id=user_id
        )
    
    await update.message.reply_text(message)

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show help message"""
    if not update or not update.message:
        return
        
    help_text = """
🤖 Referral Bot Help

Commands:
/start - Get your referral link and join the bot
/progress - Check your referral progress
/help - Show this help message

How it works:
1. Use /start to get your unique referral link
2. Share your link with friends
3. When 5 people join using your link, you get private channel access!

Your referral link format:
https://t.me/{bot_username}?start=YOUR_USER_ID

Good luck! 🍀
    """.format(bot_username=BOT_USERNAME)
    
    await update.message.reply_text(help_text)

async def admin_stats_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show admin statistics (only for admin)"""
    if not update or not update.effective_user or not update.message:
        return
        
    user = update.effective_user
    
    if user.username != ADMIN_USERNAME:
        await update.message.reply_text("❌ This command is only available for admins.")
        return
    
    all_users = db.get_all_users()
    total_users = len(all_users)
    rewarded_users = sum(1 for user_data in all_users.values() if user_data["rewarded"])
    total_referrals = sum(user_data["referrals"] for user_data in all_users.values())
    
    stats_message = f"""
📊 Admin Statistics

Total Users: {total_users}
Rewarded Users: {rewarded_users}
Total Referrals: {total_referrals}

Commands:
/start clear_db - Clear database
/admin_stats - Show these statistics
    """
    
    await update.message.reply_text(stats_message)

async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE):
    """Handle errors"""
    logger.error(f"Update {update} caused error {context.error}")

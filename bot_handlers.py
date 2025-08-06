import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, CallbackQueryHandler
from database import db
from config import *

async def create_winner_invite_link(context: ContextTypes.DEFAULT_TYPE) -> str:
    """Create a fresh one-time invite link for each winner"""
    try:
        channel_id = -1002042520416  # Private IELTS SAT channel ID
        
        # Create a fresh one-time invite link for this specific winner
        invite_link = await context.bot.create_chat_invite_link(
            chat_id=channel_id,
            member_limit=1,  # One person only
            creates_join_request=False,
            name=f"Referral Reward - Winner Access"
        )
        
        logger.info(f"Created fresh invite link: {invite_link.invite_link}")
        return invite_link.invite_link
        
    except Exception as e:
        logger.error(f"Failed to create winner invite link: {e}")
        # Return the default link as fallback
        return PRIVATE_CHANNEL_LINK

# Set up logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

async def check_channel_subscription(context: ContextTypes.DEFAULT_TYPE, user_id: str) -> bool:
    """Check if user is subscribed to mandatory channel"""
    try:
        member = await context.bot.get_chat_member(chat_id=MANDATORY_CHANNEL_ID, user_id=int(user_id))
        return member.status in ['member', 'administrator', 'creator']
    except Exception as e:
        logger.error(f"Error checking channel subscription for {user_id}: {e}")
        # If we can't check, allow access (fallback)
        return True

def get_channel_subscription_keyboard():
    """Create keyboard for channel subscription"""
    keyboard = [
        [
            InlineKeyboardButton("📢 Join Channel", url=MANDATORY_CHANNEL_LINK),
            InlineKeyboardButton("✅ Check Subscription", callback_data="check_subscription")
        ]
    ]
    return InlineKeyboardMarkup(keyboard)

def get_main_keyboard():
    """Create main inline keyboard with buttons"""
    keyboard = [
        [
            InlineKeyboardButton("📊 Status", callback_data="status"),
            InlineKeyboardButton("🔗 Get Referral Link", callback_data="referral_link")
        ],
        [
            InlineKeyboardButton("❓ Help", callback_data="help")
        ]
    ]
    return InlineKeyboardMarkup(keyboard)

def get_admin_keyboard():
    """Create admin inline keyboard with admin controls"""
    keyboard = [
        [
            InlineKeyboardButton("📊 Statistics", callback_data="admin_stats"),
            InlineKeyboardButton("👥 Recent Users", callback_data="recent_users")
        ],
        [
            InlineKeyboardButton("🏆 Top Referrers", callback_data="top_referrers"),
            InlineKeyboardButton("🔗 Referral Tree", callback_data="referral_tree")
        ],
        [
            InlineKeyboardButton("🗑️ Clear Database", callback_data="clear_db"),
            InlineKeyboardButton("🔄 Refresh", callback_data="admin_refresh")
        ]
    ]
    return InlineKeyboardMarkup(keyboard)

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /start command with optional referral parameter"""
    if not update or not update.effective_user or not update.message:
        return
        
    user = update.effective_user
    user_id = str(user.id)
    
    logger.info(f"Start command from user {user_id}, args: {context.args}")
    
    # Skip channel check for admin
    if user_id != ADMIN_USER_ID:
        # Check if user is subscribed to mandatory channel
        is_subscribed = await check_channel_subscription(context, user_id)
        if not is_subscribed:
            keyboard = get_channel_subscription_keyboard()
            await update.message.reply_text(
                MANDATORY_CHANNEL_MESSAGE.format(channel_link=MANDATORY_CHANNEL_LINK),
                reply_markup=keyboard
            )
            return
    
    # Check if user is admin requesting database clear
    if user_id == ADMIN_USER_ID and context.args and context.args[0] == "clear_db":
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
        # Existing user - show welcome back message with buttons
        current_referrals = db.get_referral_count(user_id)
        
        if db.is_user_rewarded(user_id):
            message = f"🎊 Welcome back! You've unlocked the private channel!\n\nYour referrals: {current_referrals}/{REQUIRED_REFERRALS}\n\nPrivate channel: {PRIVATE_CHANNEL_LINK}"
        else:
            remaining = max(0, REQUIRED_REFERRALS - current_referrals)
            message = f"👋 Welcome back!\n\nYour progress: {current_referrals}/{REQUIRED_REFERRALS} referrals\nRemaining: {remaining}\n\nUse the buttons below to navigate:"
        
        # Show admin panel for admin users
        if user_id == ADMIN_USER_ID:
            keyboard = get_admin_keyboard()
            message += "\n\n🔧 Admin panel available!"
        else:
            keyboard = get_main_keyboard()
        
        await update.message.reply_text(message, reply_markup=keyboard)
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
    
    # Check if user was invited by someone
    if referrer_id and success:
        # User was successfully referred
        welcome_msg = INVITED_BY_MESSAGE + "\n\n" + WELCOME_MESSAGE.format(
            bot_username=BOT_USERNAME,
            user_id=user_id,
            required=REQUIRED_REFERRALS,
            current=current_referrals
        )
    else:
        # Regular new user
        welcome_msg = WELCOME_MESSAGE.format(
            bot_username=BOT_USERNAME,
            user_id=user_id,
            required=REQUIRED_REFERRALS,
            current=current_referrals
        )
    
    # Add buttons
    keyboard = get_main_keyboard()
    await update.message.reply_text(welcome_msg, reply_markup=keyboard)
    
    # If this was a successful referral, notify the referrer
    if referrer_id and success:
        referrer_referrals = db.get_referral_count(referrer_id)
        logger.info(f"Successful referral! Referrer {referrer_id} now has {referrer_referrals} referrals")
        
        if referrer_referrals >= REQUIRED_REFERRALS and not db.is_user_rewarded(referrer_id):
            # Referrer reached the goal!
            db.mark_user_rewarded(referrer_id)
            
            # Create a fresh one-time invite link for this winner
            fresh_invite = await create_winner_invite_link(context)
            
            reward_msg = REWARD_MESSAGE.format(
                required=REQUIRED_REFERRALS,
                channel_link=fresh_invite
            )
            try:
                await context.bot.send_message(chat_id=referrer_id, text=reward_msg)
                logger.info(f"Sent reward message with fresh invite link to {referrer_id}")
            except Exception as e:
                logger.error(f"Failed to send reward message to {referrer_id}: {e}")
        else:
            # Notify referrer of successful referral
            remaining = max(0, REQUIRED_REFERRALS - referrer_referrals)
            remaining_text = f"Only {remaining} more referrals needed!" if remaining > 0 else "Goal reached! 🎉"
            
            notification_msg = REFERRAL_NOTIFICATION.format(
                current=referrer_referrals,
                required=REQUIRED_REFERRALS,
                remaining_text=remaining_text
            )
            try:
                await context.bot.send_message(chat_id=referrer_id, text=notification_msg)
                logger.info(f"Sent referral notification to {referrer_id}")
            except Exception as e:
                logger.error(f"Failed to send referral notification to {referrer_id}: {e}")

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
        # Create a fresh invite link for rewarded users checking their progress
        fresh_invite = await create_winner_invite_link(context)
        message = f"🎊 You've already unlocked the private channel!\n\nYour referrals: {current_referrals}/{REQUIRED_REFERRALS}\n\nPrivate channel: {fresh_invite}"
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
    
    if str(user.id) != ADMIN_USER_ID:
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

async def admin_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Dedicated admin command"""
    if not update or not update.effective_user or not update.message:
        return
        
    user = update.effective_user
    
    if str(user.id) != ADMIN_USER_ID:
        await update.message.reply_text("❌ This command is only available for admins.")
        return
    
    stats = db.get_statistics()
    keyboard = get_admin_keyboard()
    
    admin_message = f"""
🔧 Admin Panel

Welcome back, {user.first_name}!

📊 Quick Stats:
👥 Total Users: {stats['total_users']}
🎁 Rewarded: {stats['rewarded_users']}
🔗 Total Referrals: {stats['total_referrals']}
💯 Success Rate: {stats['success_rate']:.1f}%

Use the buttons below to manage your bot:
    """
    
    await update.message.reply_text(admin_message, reply_markup=keyboard)

async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle inline button callbacks"""
    if not update.callback_query:
        return
        
    query = update.callback_query
    await query.answer()
    
    user = query.from_user
    user_id = str(user.id)
    data = query.data
    
    logger.info(f"Button callback from user {user_id}: {data}")
    
    if data == "status":
        # Show user status
        if not db.user_exists(user_id):
            await query.edit_message_text("❌ You need to /start the bot first!")
            return
            
        current_referrals = db.get_referral_count(user_id)
        remaining = max(0, REQUIRED_REFERRALS - current_referrals)
        
        if db.is_user_rewarded(user_id):
            # Create fresh invite link for rewarded users
            fresh_invite = await create_winner_invite_link(context)
            message = f"🎊 Status: Rewarded!\n\nReferrals: {current_referrals}/{REQUIRED_REFERRALS}\nPrivate channel: {fresh_invite}"
        else:
            message = f"📊 Your Status\n\nReferrals: {current_referrals}/{REQUIRED_REFERRALS}\nRemaining: {remaining}\n\nKeep sharing to unlock rewards!"
            
        keyboard = get_main_keyboard()
        await query.edit_message_text(message, reply_markup=keyboard)
        
    elif data == "referral_link":
        # Show referral link
        referral_link = f"https://t.me/{BOT_USERNAME}?start={user_id}"
        message = f"🔗 Your Referral Link:\n\n{referral_link}\n\nShare this link with friends to earn referrals!"
        
        keyboard = get_main_keyboard()
        await query.edit_message_text(message, reply_markup=keyboard)
        
    elif data == "help":
        # Show help
        help_text = f"""
❓ Help & Instructions

🎯 Goal: Get {REQUIRED_REFERRALS} people to join using your referral link

📋 How it works:
1. Get your referral link using the button above
2. Share it with friends
3. When they join, you get credit
4. Reach {REQUIRED_REFERRALS} referrals to unlock private channel access

📊 Use 'Status' to check your progress
🔗 Use 'Get Referral Link' to share with others

Good luck! 🍀
        """
        
        keyboard = get_main_keyboard()
        await query.edit_message_text(help_text, reply_markup=keyboard)
        
    # Admin panel callbacks
    elif data == "admin_stats" and user_id == ADMIN_USER_ID:
        stats = db.get_statistics()
        
        stats_message = f"""
📊 Comprehensive Statistics

👥 Total Users: {stats['total_users']}
🎁 Rewarded Users: {stats['rewarded_users']}
🔗 Total Referrals: {stats['total_referrals']}
📈 Average Referrals/User: {stats['avg_referrals']:.1f}
💯 Success Rate: {stats['success_rate']:.1f}%

📊 User Breakdown:
└ 🔗 Referred Users: {stats['referred_users']}
└ 🚪 Direct Joins: {stats['direct_joins']}

🕐 Updated: Just now
        """
        
        keyboard = get_admin_keyboard()
        await query.edit_message_text(stats_message, reply_markup=keyboard)
        
    elif data == "recent_users" and user_id == ADMIN_USER_ID:
        recent_users = db.get_recent_users(10)
        
        if not recent_users:
            message = "👥 Recent Users\n\nNo users found in database."
        else:
            user_lines = []
            for i, user_data in enumerate(recent_users, 1):
                status = "🎁" if user_data["rewarded"] else "⏳"
                referred_by = user_data["referred_by"]
                if referred_by == "Direct join":
                    ref_text = "🚪 Direct"
                else:
                    ref_text = f"🔗 By {referred_by[-6:]}"  # Show last 6 digits
                
                user_lines.append(f"{status} {i}. ID: ...{user_data['user_id'][-6:]} | Refs: {user_data['referrals']} | {ref_text}")
            
            message = f"👥 Recent Users (Last 10)\n\n" + "\n".join(user_lines)
            
        keyboard = get_admin_keyboard()
        await query.edit_message_text(message, reply_markup=keyboard)
        
    elif data == "top_referrers" and user_id == ADMIN_USER_ID:
        top_referrers = db.get_top_referrers(10)
        
        if not top_referrers:
            message = "🏆 Top Referrers\n\nNo users with referrals yet."
        else:
            referrer_lines = []
            for i, user_data in enumerate(top_referrers, 1):
                status = "🎁" if user_data["rewarded"] else "⏳"
                medal = "🥇" if i == 1 else "🥈" if i == 2 else "🥉" if i == 3 else f"{i}."
                
                referrer_lines.append(f"{medal} {status} ID: ...{user_data['user_id'][-6:]} | {user_data['referrals']} referrals")
            
            message = f"🏆 Top Referrers\n\n" + "\n".join(referrer_lines)
            
        keyboard = get_admin_keyboard()
        await query.edit_message_text(message, reply_markup=keyboard)
        
    elif data == "referral_tree" and user_id == ADMIN_USER_ID:
        all_users = db.get_all_users()
        
        # Find users with most complex referral trees
        tree_info = []
        for user_id in all_users.keys():
            chain = db.get_referral_chain(user_id)
            if len(chain) > 1:  # Has referral relationship
                tree_info.append({
                    "user_id": user_id,
                    "chain_length": len(chain),
                    "referrer": chain[-1] if len(chain) > 1 else None
                })
        
        if not tree_info:
            message = "🔗 Referral Tree\n\nNo referral relationships found."
        else:
            # Group by referrer
            referrer_groups = {}
            for info in tree_info:
                referrer = info["referrer"]
                if referrer not in referrer_groups:
                    referrer_groups[referrer] = []
                referrer_groups[referrer].append(info["user_id"])
            
            tree_lines = []
            for referrer, referred_users in list(referrer_groups.items())[:5]:  # Show top 5 referrers
                tree_lines.append(f"🌳 ...{referrer[-6:]} → {len(referred_users)} users")
                for user in referred_users[:3]:  # Show first 3 referred users
                    tree_lines.append(f"    └ ...{user[-6:]}")
                if len(referred_users) > 3:
                    tree_lines.append(f"    └ ... and {len(referred_users) - 3} more")
            
            message = f"🔗 Referral Tree (Top 5)\n\n" + "\n".join(tree_lines)
            
        keyboard = get_admin_keyboard()
        await query.edit_message_text(message, reply_markup=keyboard)
        
    elif data == "clear_db" and user_id == ADMIN_USER_ID:
        db.clear_database()
        message = "✅ Database cleared successfully!\n\nAll user data and referrals have been reset."
        
        keyboard = get_admin_keyboard()
        await query.edit_message_text(message, reply_markup=keyboard)
        

        
    elif data == "admin_refresh" and user_id == ADMIN_USER_ID:
        message = "🔧 Admin Panel\n\nChoose an option from the buttons below:"
        keyboard = get_admin_keyboard()
        await query.edit_message_text(message, reply_markup=keyboard)
        
    elif data == "check_subscription":
        # Check if user is now subscribed to mandatory channel
        is_subscribed = await check_channel_subscription(context, user_id)
        if is_subscribed:
            # User is subscribed, allow them to continue
            message = "✅ Great! You're now subscribed to our channel.\n\nSend /start to begin using the bot!"
            await query.edit_message_text(message)
        else:
            # Still not subscribed
            keyboard = get_channel_subscription_keyboard()
            await query.edit_message_text(
                NOT_SUBSCRIBED_MESSAGE.format(channel_link=MANDATORY_CHANNEL_LINK),
                reply_markup=keyboard
            )

async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE):
    """Handle errors"""
    logger.error(f"Update {update} caused error {context.error}")

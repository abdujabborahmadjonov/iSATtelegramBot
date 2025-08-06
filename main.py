import logging
from telegram.ext import Application, CommandHandler, MessageHandler, filters, CallbackQueryHandler
from bot_handlers import (
    start_command,
    progress_command,
    help_command,
    admin_stats_command,
    admin_command,
    button_callback,
    error_handler
)
from config import BOT_TOKEN

# Set up logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

def main():
    """Start the bot"""
    # Create application
    application = Application.builder().token(BOT_TOKEN).build()
    
    # Add command handlers
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("progress", progress_command))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("admin_stats", admin_stats_command))
    application.add_handler(CommandHandler("admin", admin_command))
    
    # Add callback query handler for inline buttons
    application.add_handler(CallbackQueryHandler(button_callback))
    
    # Add error handler
    application.add_error_handler(error_handler)
    
    # Log startup
    logger.info("Starting Referral Bot...")
    
    # Start the bot
    print("🤖 Referral Bot is starting...")
    print("Bot username: @isat800bot")
    print("Admin: @abduajbbor_ahmadjonov")
    print("Required referrals: 5")
    print("\nBot is running! Press Ctrl+C to stop.")
    
    # Run the bot
    application.run_polling(allowed_updates=["message", "callback_query"])

if __name__ == '__main__':
    main()

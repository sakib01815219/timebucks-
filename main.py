"""
TimeBucks Bot - Main Entry Point
=================================
Starts the Telegram bot (python-telegram-bot v20+, polling mode).
The Flask postback server runs separately via app.py / wsgi.py.

Run locally:  python main.py
On Render:    Procfile starts gunicorn for Flask + a worker for the bot.
"""

import asyncio
import logging
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler,
    MessageHandler, filters, ContextTypes,
)

from bot import config, database
from bot.keyboards import main_menu_kb, back_kb, withdrawal_menu_kb

from bot.handlers.start import (
    start_command, check_joined_cb, main_menu_cb, show_main_menu,
)
from bot.handlers.task import (
    task_menu_cb, task_mylink_cb, task_howto_cb,
)
from bot.handlers.balance import balance_menu_cb
from bot.handlers.referral import referral_menu_cb
from bot.handlers.support import support_menu_cb
from bot.handlers.about import about_menu_cb
from bot.handlers.withdrawal import (
    withdrawal_menu_cb, wd_request_cb, wd_history_cb, wd_cancel_cb,
    wd_amount, wd_number, wd_screenshot, withdrawal_conv, WD_AMOUNT,
    WD_NUMBER, WD_SCREENSHOT,
)
from bot.handlers.admin import (
    admin_start, admin_stats_cb, admin_broadcast_cb, admin_wd_cb,
    admin_users_cb, admin_ban_cb, admin_addbal_cb,
    approve_withdrawal, reject_withdrawal, ban_cmd, unban_cmd, addbal_cmd,
    admin_broadcast_conv, ADMIN_BROADCAST, is_admin,
)

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# KEYWORD CATCHER
# ---------------------------------------------------------------------------
# If a user has NOT joined channel+group, ANY text/keyword they send is
# blocked and they are shown the join prompt instead.
# ---------------------------------------------------------------------------
from bot.handlers.start import is_user_joined
from bot.keyboards import force_sub_kb


async def keyword_catcher(update, context):
    """Block all messages from users who haven't joined channel+group."""
    if update.effective_user is None:
        return
    # Admin always allowed
    if is_admin(update.effective_user.id):
        return
    # Banned users ignored
    if database.is_banned(update.effective_user.id):
        return
    joined = await is_user_joined(update, context)
    if not joined:
        text = (
            "🔒 *Access Restricted*\n\n"
            "Please join our Channel and Group first to use this bot.\n\n"
            f"📢 {config.CHANNEL_URL}\n"
            f"👥 {config.GROUP_URL}\n\n"
            "After joining, press *✅ I Joined*."
        )
        if update.callback_query:
            await update.callback_query.edit_message_text(text, reply_markup=force_sub_kb(),
                                                           parse_mode="Markdown")
        else:
            await update.message.reply_markdown(text, reply_markup=force_sub_kb())
        return


# ---------------------------------------------------------------------------
# BUILD APPLICATION
# ---------------------------------------------------------------------------
def build_application() -> Application:
    app = Application.builder().token(config.BOT_TOKEN).build()

    # ---- /start ----
    app.add_handler(CommandHandler("start", start_command))

    # ---- Admin commands ----
    app.add_handler(CommandHandler("admin", admin_start))
    app.add_handler(CommandHandler("approve", approve_withdrawal))
    app.add_handler(CommandHandler("reject", reject_withdrawal))
    app.add_handler(CommandHandler("ban", ban_cmd))
    app.add_handler(CommandHandler("unban", unban_cmd))
    app.add_handler(CommandHandler("addbal", addbal_cmd))

    # ---- Broadcast conversation (entry point set inside admin.py) ----
    app.add_handler(admin_broadcast_conv)

    # ---- Withdrawal conversation (entry point set inside withdrawal.py) ----
    app.add_handler(withdrawal_conv)

    # ---- Callback query router (menu navigation) ----
    app.add_handler(CallbackQueryHandler(check_joined_cb, pattern="^check_joined$"))
    app.add_handler(CallbackQueryHandler(main_menu_cb, pattern="^menu_back$"))
    app.add_handler(CallbackQueryHandler(task_menu_cb, pattern="^menu_task$"))
    app.add_handler(CallbackQueryHandler(balance_menu_cb, pattern="^menu_balance$"))
    app.add_handler(CallbackQueryHandler(referral_menu_cb, pattern="^menu_referral$"))
    app.add_handler(CallbackQueryHandler(withdrawal_menu_cb, pattern="^menu_withdrawal$"))
    app.add_handler(CallbackQueryHandler(support_menu_cb, pattern="^menu_support$"))
    app.add_handler(CallbackQueryHandler(about_menu_cb, pattern="^menu_about$"))

    app.add_handler(CallbackQueryHandler(task_mylink_cb, pattern="^task_mylink$"))
    app.add_handler(CallbackQueryHandler(task_howto_cb, pattern="^task_howto$"))

    app.add_handler(CallbackQueryHandler(wd_history_cb, pattern="^wd_history$"))
    app.add_handler(CallbackQueryHandler(wd_cancel_cb, pattern="^wd_cancel$"))

    # Admin panel callbacks
    app.add_handler(CallbackQueryHandler(admin_stats_cb, pattern="^admin_stats$"))
    app.add_handler(CallbackQueryHandler(admin_broadcast_cb, pattern="^admin_broadcast$"))
    app.add_handler(CallbackQueryHandler(admin_wd_cb, pattern="^admin_wd$"))
    app.add_handler(CallbackQueryHandler(admin_users_cb, pattern="^admin_users$"))
    app.add_handler(CallbackQueryHandler(admin_ban_cb, pattern="^admin_ban$"))
    app.add_handler(CallbackQueryHandler(admin_addbal_cb, pattern="^admin_addbal$"))

    # ---- Keyword catcher: blocks any text from non-joined users ----
    app.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, keyword_catcher), group=-1
    )

    return app


def run_bot():
    """Run the bot with polling (local dev or Render worker)."""
    app = build_application()
    logger.info("Starting TimeBucks bot in polling mode...")
    app.run_polling(allowed_updates=["message", "callback_query"])


if __name__ == "__main__":
    run_bot()

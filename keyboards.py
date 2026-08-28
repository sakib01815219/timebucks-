"""
TimeBucks Bot - Keyboards
==========================
All inline & reply keyboards used across the bot, including BACK buttons
on every sub-menu.
"""

from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from . import config


# ---------------------------------------------------------------------------
# MAIN MENU
# ---------------------------------------------------------------------------
def main_menu_kb():
    kb = [
        [InlineKeyboardButton("✅ Task", callback_data="menu_task")],
        [
            InlineKeyboardButton("💰 Balance", callback_data="menu_balance"),
            InlineKeyboardButton("👥 Referral", callback_data="menu_referral"),
        ],
        [InlineKeyboardButton("💸 Withdrawal", callback_data="menu_withdrawal")],
        [InlineKeyboardButton("🆘 Support", callback_data="menu_support")],
        [InlineKeyboardButton("ℹ️ About", callback_data="menu_about")],
    ]
    return InlineKeyboardMarkup(kb)


# ---------------------------------------------------------------------------
# BACK BUTTONS (used on every sub-menu)
# ---------------------------------------------------------------------------
def back_kb():
    return InlineKeyboardMarkup(
        [[InlineKeyboardButton("⬅️ Back", callback_data="menu_back")]]
    )


def back_to_withdrawal_kb():
    return InlineKeyboardMarkup(
        [[InlineKeyboardButton("⬅️ Back", callback_data="menu_withdrawal")]]
    )


# ---------------------------------------------------------------------------
# FORCE SUB (channel + group join)
# ---------------------------------------------------------------------------
def force_sub_kb():
    kb = [
        [InlineKeyboardButton("📢 Join Channel", url=config.CHANNEL_URL)],
        [InlineKeyboardButton("👥 Join Group", url=config.GROUP_URL)],
        [InlineKeyboardButton("✅ I Joined", callback_data="check_joined")],
    ]
    return InlineKeyboardMarkup(kb)


# ---------------------------------------------------------------------------
# TASK MENU
# ---------------------------------------------------------------------------
def task_menu_kb():
    kb = [
        [InlineKeyboardButton("🚀 Open CPAlead Tasks", url=config.CPALEAD_REFERRAL_LINK)],
        [InlineKeyboardButton("🎁 My Referral Link", callback_data="task_mylink")],
        [InlineKeyboardButton("📋 How to Complete Tasks", callback_data="task_howto")],
        [InlineKeyboardButton("⬅️ Back", callback_data="menu_back")],
    ]
    return InlineKeyboardMarkup(kb)


# ---------------------------------------------------------------------------
# WITHDRAWAL MENU
# ---------------------------------------------------------------------------
def withdrawal_menu_kb():
    kb = [
        [InlineKeyboardButton("📝 Request Withdrawal", callback_data="wd_request")],
        [InlineKeyboardButton("📊 My Withdrawals", callback_data="wd_history")],
        [InlineKeyboardButton("⬅️ Back", callback_data="menu_back")],
    ]
    return InlineKeyboardMarkup(kb)


def cancel_kb():
    return InlineKeyboardMarkup(
        [[InlineKeyboardButton("❌ Cancel", callback_data="wd_cancel")]]
    )


# ---------------------------------------------------------------------------
# SUPPORT MENU
# ---------------------------------------------------------------------------
def support_menu_kb():
    kb = [
        [InlineKeyboardButton("👤 Contact Admin", url=f"https://t.me/{config.ADMIN_USERNAME}")],
        [InlineKeyboardButton("👥 Support Group", url=config.GROUP_URL)],
        [InlineKeyboardButton("📢 Official Channel", url=config.CHANNEL_URL)],
        [InlineKeyboardButton("⬅️ Back", callback_data="menu_back")],
    ]
    return InlineKeyboardMarkup(kb)


# ---------------------------------------------------------------------------
# ABOUT MENU
# ---------------------------------------------------------------------------
def about_menu_kb():
    kb = [
        [InlineKeyboardButton("📢 Official Channel", url=config.CHANNEL_URL)],
        [InlineKeyboardButton("⬅️ Back", callback_data="menu_back")],
    ]
    return InlineKeyboardMarkup(kb)


# ---------------------------------------------------------------------------
# ADMIN PANEL
# ---------------------------------------------------------------------------
def admin_menu_kb():
    kb = [
        [InlineKeyboardButton("📊 Statistics", callback_data="admin_stats")],
        [InlineKeyboardButton("📣 Broadcast", callback_data="admin_broadcast")],
        [InlineKeyboardButton("💸 Pending Withdrawals", callback_data="admin_wd")],
        [InlineKeyboardButton("👥 All Users", callback_data="admin_users")],
        [InlineKeyboardButton("🚫 Ban / Unban User", callback_data="admin_ban")],
        [InlineKeyboardButton("💵 Add Balance", callback_data="admin_addbal")],
        [InlineKeyboardButton("⬅️ Back", callback_data="menu_back")],
    ]
    return InlineKeyboardMarkup(kb)

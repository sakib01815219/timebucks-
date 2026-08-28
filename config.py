"""
TimeBucks Bot - Configuration File
====================================
All sensitive values are loaded from environment variables (for Render deployment).
Fallback default values are provided for local testing.

HOW TO CHANGE SETTINGS:
- On Render: Go to your service -> Environment -> add each variable.
- Locally: Create a .env file (see .env.example) or export variables in terminal.
"""

import os
from dotenv import load_dotenv

load_dotenv()

# ---------------------------------------------------------------------------
# TELEGRAM BOT SETTINGS
# ---------------------------------------------------------------------------
BOT_TOKEN = os.getenv("BOT_TOKEN", "8949313029:AAEmKfbwh2pHXZr0tS2OI8R9BAjmJ-VdD4M")
BOT_USERNAME = os.getenv("BOT_USERNAME", "timebucks_money_bot")

# ---------------------------------------------------------------------------
# ADMIN SETTINGS
# ---------------------------------------------------------------------------
ADMIN_ID = int(os.getenv("ADMIN_ID", "8711866350"))
ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "sakibvai_official")

# ---------------------------------------------------------------------------
# FORCE SUBSCRIPTION (Channel + Group)
# Users MUST join these before the bot responds to any keyword/command.
# ---------------------------------------------------------------------------
CHANNEL_USERNAME = os.getenv("CHANNEL_USERNAME", "OfficialNetworkChennel")  # https://t.me/OfficialNetworkChennel
GROUP_USERNAME = os.getenv("GROUP_USERNAME", "official_network_group")     # https://t.me/official_network_group
CHANNEL_URL = os.getenv("CHANNEL_URL", "https://t.me/OfficialNetworkChennel")
GROUP_URL = os.getenv("GROUP_URL", "https://t.me/official_network_group")

# ---------------------------------------------------------------------------
# CPAlead SETTINGS
# ---------------------------------------------------------------------------
CPALEAD_API_KEY = os.getenv("CPALEAD_API_KEY", "14695462d9f5485bb83e6b55970bd447")
CPALEAD_REFERRAL_LINK = os.getenv(
    "CPALEAD_REFERRAL_LINK",
    "https://www.cpalead.com/register?ref=3355555",
)
# Sub ID prefix used to track which Telegram user completed an offer.
# We use the Telegram user id as the sub_id.
CPALEAD_SUB_ID_PREFIX = os.getenv("CPALEAD_SUB_ID_PREFIX", "tb_")

# ---------------------------------------------------------------------------
# SECURITY / PASSWORDS
# ---------------------------------------------------------------------------
# Master password used across all services (Render, CPAlead dashboard, etc.)
MASTER_PASSWORD = os.getenv("MASTER_PASSWORD", "SakibSecretKey@2026#9XvL8mQ2")
# Secret token used to verify CPAlead postback requests.
POSTBACK_SECRET = os.getenv("POSTBACK_SECRET", "SakibSecretKey@2026#9XvL8mQ2")

# ---------------------------------------------------------------------------
# ECONOMY SETTINGS
# ---------------------------------------------------------------------------
# Reward given to a user when their referral completes a task (in points/coins).
REFERRAL_TASK_REWARD = float(os.getenv("REFERRAL_TASK_REWARD", "10"))
# Minimum balance required to request a withdrawal.
MIN_WITHDRAWAL = float(os.getenv("MIN_WITHDRAWAL", "100"))
# Currency label shown in the bot.
CURRENCY = os.getenv("CURRENCY", "Points")

# ---------------------------------------------------------------------------
# DATABASE
# ---------------------------------------------------------------------------
DATABASE_PATH = os.getenv("DATABASE_PATH", "timebucks.db")

# ---------------------------------------------------------------------------
# FLASK SERVER (for postback)
# ---------------------------------------------------------------------------
FLASK_PORT = int(os.getenv("PORT", "10000"))
FLASK_HOST = os.getenv("HOST", "0.0.0.0")

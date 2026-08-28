"""
TimeBucks Bot - Flask Application
==================================
This Flask app does TWO jobs:
  1. Receives CPAlead postback calls on  /cpalead_postback
  2. Keeps the Telegram bot running in the same process (background thread)
     so a single Render web service runs everything.

CPAlead postback URL to set in your CPAlead dashboard:
  https://<your-render-app>.onrender.com/cpalead_postback

Variables CPAlead sends (we accept several variants):
  subid / sub_id  -> tb_<telegram_user_id>
  campaignid      -> offer id
  payout / amount -> USD paid
  status          -> 'completed' or 'reversed'
"""

import threading
import logging

from flask import Flask, request, jsonify
from bot import config
from bot.cpalead_api import process_postback

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# ---------------------------------------------------------------------------
# Start the Telegram bot in a background thread (only once)
# ---------------------------------------------------------------------------
_bot_thread_started = False


def _start_bot_thread():
    global _bot_thread_started
    if _bot_thread_started:
        return
    _bot_thread_started = True
    try:
        from main import run_bot
        t = threading.Thread(target=run_bot, daemon=True)
        t.start()
        logger.info("Telegram bot thread started.")
    except Exception as e:
        logger.error(f"Failed to start bot thread: {e}")


@app.before_request
def _ensure_bot():
    _start_bot_thread()


# ---------------------------------------------------------------------------
# CPAlead POSTBACK ENDPOINT
# ---------------------------------------------------------------------------
@app.route("/cpalead_postback", methods=["GET", "POST"])
def cpalead_postback():
    """Receive CPAlead postback and credit the user's balance."""
    # Accept both GET and POST; gather all args
    if request.method == "POST":
        args = request.form.to_dict() if request.form else request.get_json(silent=True) or {}
    else:
        args = request.args.to_dict()

    logger.info(f"CPAlead postback received: {args}")

    # Optional secret verification (uncomment if you set a secret in CPAlead)
    # if args.get("secret") != config.POSTBACK_SECRET:
    #     return "ERROR: bad secret", 403

    try:
        result = process_postback(args)
        logger.info(f"Postback result: {result}")
        return result, 200
    except Exception as e:
        logger.error(f"Postback error: {e}")
        return f"ERROR: {e}", 500


# ---------------------------------------------------------------------------
# Health check endpoint (Render uses this)
# ---------------------------------------------------------------------------
@app.route("/")
def index():
    return "TimeBucks Bot is running ✅", 200


@app.route("/health")
def health():
    return jsonify({"status": "ok"}), 200


if __name__ == "__main__":
    app.run(host=config.FLASK_HOST, port=config.FLASK_PORT)

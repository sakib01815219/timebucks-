"""
TimeBucks Bot - CPAlead API & Postback Helper
==============================================
Handles:
  1. Building a CPAlead offer link tagged with the Telegram user id (sub_id).
  2. Processing the CPAlead postback that hits our Flask server.

CPAlead Postback Variables (sent by CPAlead to our /cpalead_postback endpoint):
  - subid      : the sub_id we passed (here: tb_<telegram_user_id>)
  - campaignid : the offer id
  - payout     : how much CPAlead paid (USD)
  - track_id   : tracking id (optional)
  - status     : 'completed' or 'reversed'

We credit the Telegram user balance = payout (converted to points if needed).
"""


from . import config
from . import database


def build_offer_link(user_id: int) -> str:
    """
    Build the CPAlead offer-wall / referral link tagged with the user id
    so postback knows who completed the task.
    """
    sub = f"{config.CPALEAD_SUB_ID_PREFIX}{user_id}"
    # CPAlead referral link with sub_id appended
    return f"{config.CPALEAD_REFERRAL_LINK}&subid={sub}"


def extract_user_id_from_sub(sub_id: str):
    """Convert sub_id 'tb_123456' -> 123456 (int) or None."""
    if not sub_id:
        return None
    try:
        if sub_id.startswith(config.CPALEAD_SUB_ID_PREFIX):
            return int(sub_id[len(config.CPALEAD_SUB_ID_PREFIX):])
        return int(sub_id)
    except (ValueError, TypeError):
        return None


def process_postback(args: dict) -> str:
    """
    Called by the Flask route when CPAlead sends a postback.
    Returns a plain-text response string for CPAlead.
    """
    sub_id = args.get("subid") or args.get("sub_id") or ""
    campaign_id = args.get("campaignid") or args.get("campaign_id") or ""
    payout_raw = args.get("payout") or args.get("amount") or "0"
    status = (args.get("status") or "completed").lower()
    track_id = args.get("track_id") or ""

    user_id = extract_user_id_from_sub(sub_id)
    if not user_id:
        return "ERROR: invalid subid"

    try:
        payout = float(payout_raw)
    except (ValueError, TypeError):
        payout = 0.0

    # Amount credited to user balance = the payout value.
    # (You can multiply by a factor here if you use points instead of USD.)
    amount = payout

    if status == "reversed":
        # Reversal: deduct the amount.
        database.deduct_balance(user_id, amount)
        database.log_transaction(user_id, -amount, campaign_id, sub_id, payout)
        return "REVERSED OK"

    # Completed offer: credit the user.
    user = database.get_user(user_id)
    if not user:
        # User not in DB yet; create stub so balance can be credited.
        database.add_user(user_id, "", "")
    database.add_balance(user_id, amount)
    database.log_transaction(user_id, amount, campaign_id, sub_id, payout)

    # Referral reward: if the user was referred by someone, give the referrer a bonus.
    referrer = database.get_referrer(user_id)
    if referrer:
        database.add_balance(referrer, config.REFERRAL_TASK_REWARD)

    return "OK"


# ---------------------------------------------------------------------------
# Optional: fetch offers list from CPAlead API (for a richer task menu).
# ---------------------------------------------------------------------------
def fetch_offers():
    """Fetch available CPAlead offers via the REST API (optional)."""
    import requests
    try:
        url = f"https://cpalead.com/dashboard/reports/campaign_json.php"
        params = {
            "api_key": config.CPALEAD_API_KEY,
            "format": "json",
            "show": 5,
        }
        r = requests.get(url, params=params, timeout=15)
        if r.status_code == 200:
            return r.json()
    except Exception:
        pass
    return []

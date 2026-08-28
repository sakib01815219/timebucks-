# 🤖 TimeBucks Telegram Bot

A complete Telegram reward bot with **CPAlead task integration**, **automatic postback credit**, **referral system**, **withdrawal system with admin approval**, and **force-join (channel + group)** enforcement.

> **Bot:** @timebucks_money_bot  
> **Admin:** @sakibvai_official (ID: 8711866350)  
> **Channel:** https://t.me/OfficialNetworkChennel  
> **Group:** https://t.me/official_network_group  
> **Platform:** Render (free tier supported)

---

## 📂 Folder Structure

```
timebucks-bot/
│
├── bot/                          # Bot package
│   ├── __init__.py               # Package marker
│   ├── config.py                 # ⚙️ ALL configuration (token, admin, API keys, passwords)
│   ├── database.py               # 🗄️ SQLite database (users, balances, withdrawals, referrals)
│   ├── keyboards.py              # ⌨️ All inline keyboards + BACK buttons
│   ├── cpalead_api.py            # 🔗 CPAlead API + postback processing logic
│   └── handlers/                 # All Telegram handlers
│       ├── __init__.py
│       ├── start.py              # /start, force-sub check, main menu, back navigation
│       ├── task.py               # CPAlead task section + referral link
│       ├── balance.py            # Balance checker
│       ├── referral.py           # Referral link + stats
│       ├── withdrawal.py         # Withdrawal flow (amount → number → screenshot)
│       ├── support.py            # Support (admin + group + channel)
│       ├── about.py              # Bot information
│       └── admin.py              # Admin panel (broadcast, approve, ban, addbal, stats)
│
├── app.py                        # 🌐 Flask app + CPAlead postback endpoint
├── wsgi.py                       # 🚀 WSGI entry for Gunicorn (Render)
├── main.py                       # 🤖 Telegram bot entry (polling, background thread)
├── requirements.txt              # 📦 Python dependencies
├── Procfile                      # ⚙️ Render/Heroku process definition
├── render.yaml                   # ⚙️ Render blueprint (auto-config)
├── runtime.txt                   # 🐍 Python version
├── .env.example                  # 📋 Environment variables template
├── .gitignore                    # 🚫 Git ignore rules
└── README.md                     # 📖 This file
```

### 📄 Where to place each file

| File / Folder | Purpose | Change it? |
|---|---|---|
| `bot/config.py` | Holds ALL settings (token, admin, channels, CPAlead API, passwords). Also reads from env vars on Render. | ✅ Edit defaults here or set env vars on Render |
| `bot/database.py` | SQLite tables & queries. **Do not edit** unless you change the schema. | ❌ No |
| `bot/keyboards.py` | Every button layout incl. **BACK buttons**. Edit text/emojis here. | ✅ Yes (cosmetic) |
| `bot/cpalead_api.py` | Builds your CPAlead offer link + processes postback credits. | ✅ Edit reward multiplier if needed |
| `bot/handlers/*.py` | Each menu's logic. Edit messages / flow here. | ✅ Yes |
| `app.py` | Flask server that receives CPAlead postback. | ❌ No (unless adding more endpoints) |
| `wsgi.py` | Entry point Gunicorn loads on Render. | ❌ No |
| `main.py` | Starts the bot. Loads all handlers. | ❌ No |
| `render.yaml` | Auto-deploy config for Render. Edit env values if needed. | ✅ Yes |
| `.env.example` | Copy to `.env` for local testing. | ✅ Copy & fill |

---

## 🎯 What the Bot Does (Feature Overview)

### 1. Force Subscription (Channel + Group)
When a user sends `/start` (or any keyword), the bot checks if they joined **both** the channel and the group.  
- ❌ Not joined → bot shows **Join Channel** + **Join Group** buttons and **blocks everything else**. The user's own keywords/commands will NOT work until they join.  
- ✅ Joined → bot shows the **Main Menu**.

> ⚠️ **Important:** For this to work, the bot must be **added as Admin** in both the channel and the group, otherwise it cannot verify membership.

### 2. Main Menu
After joining, users see:
```
✅ Task
💰 Balance   👥 Referral
💸 Withdrawal
🆘 Support
ℹ️ About
```
Every sub-menu has a **⬅️ Back** button to return here.

### 3. Task Section (CPAlead / CPAGrip)
- Shows the **CPAlead referral link** tagged with the user's Telegram ID (`subid=tb_<user_id>`).
- When the user completes an offer on CPAlead, CPAlead sends a **postback** to your Flask server → the user's balance is **credited automatically**.
- Includes a "How to complete tasks" guide and the user's own referral link.

### 4. Balance
- Shows current balance + minimum withdrawal.
- Tells the user if they can withdraw or not.

### 5. Referral
- Each user gets a personal link: `https://t.me/timebucks_money_bot?start=ref_<user_id>`
- When a referred friend completes a CPAlead task, the **referrer earns a bonus** (default 10 points).
- Shows total referral count.

### 6. Withdrawal
Step-by-step flow:
1. User taps **Request Withdrawal**
2. Sends **amount** (must be ≥ minimum and ≤ balance)
3. Sends **phone/payment number** (bKash, Nagad, etc.)
4. Sends a **screenshot** (photo proof)
5. Bot **deducts the balance** (held) and forwards **screenshot + user id + number + amount** to the **admin**.
6. Admin replies with `/approve <id>` or `/reject <id>` (reject refunds the balance).
7. User is notified of the decision.

### 7. Support
- Direct link to **Admin** (DM)
- Link to **Support Group**
- Link to **Official Channel**

### 8. About
- Bot info, owner, features, total users.

### 9. Admin Panel (`/admin`)
Only the admin (ID 8711866350) can use:
- 📊 **Statistics** – total users, pending withdrawals, total balance
- 📣 **Broadcast** – send a message to ALL users
- 💸 **Pending Withdrawals** – list + approve/reject
- 👥 **All Users** – list with balances & ban status
- 🚫 **Ban / Unban** – `/ban <id>` / `/unban <id>`
- 💵 **Add Balance** – `/addbal <id> <amount>`

---

## 🔗 CPAlead Postback Setup

### Step 1 – Get your Render URL
After deploying, your app URL looks like:  
`https://timebucks-bot.onrender.com`

### Step 2 – Set the postback URL in CPAlead
Log in to CPAlead → **Postback / Tracking** → set the postback URL to:

```
https://timebucks-bot.onrender.com/cpalead_postback
```

### Step 3 – Map the sub_id
When users open the task link, the URL contains `subid=tb_<telegram_user_id>`.  
CPAlead sends this back as `subid` in the postback, and the bot credits the matching user.

### Postback variables accepted
| CPAlead sends | Used as |
|---|---|
| `subid` (or `sub_id`) | Telegram user id (after `tb_` prefix) |
| `campaignid` | Offer/campaign id (logged) |
| `payout` (or `amount`) | Amount credited to user balance |
| `status` | `completed` → credit · `reversed` → deduct |

> 💡 If you use a points system (not USD), edit the `amount = payout` line in `bot/cpalead_api.py` to multiply by a factor.

---

## 🚀 Deploy on Render

### Option A – Using render.yaml (recommended)
1. Push the `timebucks-bot/` folder to a GitHub repo.
2. Go to https://dashboard.render.com → **New** → **Blueprint**
3. Select your repo. Render auto-reads `render.yaml`.
4. Add the **secret** env vars (`BOT_TOKEN`, `MASTER_PASSWORD`, `POSTBACK_SECRET`) in the dashboard.
5. Deploy. Your URL will be `https://timebucks-bot.onrender.com`.

### Option B – Manual
1. **New** → **Web Service** → connect your GitHub repo.
2. Runtime: **Python 3**
3. Build: `pip install -r requirements.txt`
4. Start: `gunicorn wsgi:app --workers 1 --threads 4 --timeout 120`
5. Add env vars from `.env.example`.

### ⚠️ Important – Add the bot as Admin
- Add `@timebucks_money_bot` as **Administrator** to:
  - Channel: https://t.me/OfficialNetworkChennel
  - Group: https://t.me/official_network_group
- Without admin rights the bot cannot verify membership and the force-join will always block users.

---

## 💻 Run Locally

```bash
cd timebucks-bot
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Copy env file
cp .env.example .env            # Windows: copy .env.example .env

# Run Flask + bot together
python app.py
```
The Flask server starts on `http://0.0.0.0:10000` and the Telegram bot runs in a background thread.

For **bot-only** testing (no Flask):
```bash
python main.py
```

---

## 🔐 Security Notes

- The `MASTER_PASSWORD` (`SakibSecretKey@2026#9XvL8mQ2`) is used for CPAlead dashboard / Render / etc. **Do not commit it publicly.**
- On Render, set sensitive values as **secret env vars** (not in `render.yaml`).
- The `POSTBACK_SECRET` can be used to verify postback authenticity — uncomment the check in `app.py` and add `&secret=...` to your CPAlead postback URL.

---

## 🧪 Testing the Postback (without CPAlead)

Open in your browser:
```
https://timebucks-bot.onrender.com/cpalead_postback?subid=tb_8711866350&campaignid=123&payout=5&status=completed
```
You should see `OK` and the admin's balance increases by 5.

---

## 🛠 Customization Quick Guide

| Want to change... | Edit this file |
|---|---|
| Bot token / admin / channels / API key | `bot/config.py` or env vars |
| Minimum withdrawal / referral reward / currency | `bot/config.py` |
| Button text & emojis | `bot/keyboards.py` |
| Task menu messages | `bot/handlers/task.py` |
| Withdrawal flow text | `bot/handlers/withdrawal.py` |
| About text | `bot/handlers/about.py` |
| Postback reward multiplier | `bot/cpalead_api.py` → `process_postback()` |

---

## 📦 Dependencies
- `python-telegram-bot==20.7` – Telegram bot framework
- `Flask==3.0.0` – Postback web server
- `gunicorn==21.2.0` – WSGI server for Render
- `requests==2.31.0` – CPAlead API calls (optional offers list)
- `python-dotenv==1.0.0` – Load `.env` locally

---

## ❓ Troubleshooting

| Problem | Fix |
|---|---|
| Bot doesn't respond | Check `BOT_TOKEN` is correct & bot is running |
| Force-join always blocks | Add bot as **Admin** in channel & group |
| Postback returns ERROR | Check `subid` format is `tb_<user_id>` |
| Balance not credited | Verify postback URL in CPAlead dashboard points to `/cpalead_postback` |
| Render deploy fails | Check `requirements.txt` & Python version in `runtime.txt` |

---

Made with ❤️ for @sakibvai_official · TimeBucks Bot

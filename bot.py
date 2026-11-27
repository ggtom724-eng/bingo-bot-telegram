import json
import os
from pyrogram import Client, filters
from pyrogram.types import (
    ReplyKeyboardMarkup,
    KeyboardButton,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    WebAppInfo,
)

API_ID = int(os.getenv("API_ID", "123456"))
API_HASH = os.getenv("API_HASH", "your_api_hash")
BOT_TOKEN = os.getenv("BOT_TOKEN", "your_bot_token")
WEBAPP_URL = os.getenv("WEBAPP_URL", "https://your-webapp-link.com/index.html")

app = Client("bingo_bot", api_id=API_ID, api_hash=API_HASH, bot_token=BOT_TOKEN)

main_menu = ReplyKeyboardMarkup(
    [
        [KeyboardButton("🎮 Play Bingo"), KeyboardButton("💳 Deposit (Telebirr)")],
        [KeyboardButton("💰 Check Balance"), KeyboardButton("📜 Instruction")],
        [KeyboardButton("👥 Invite"), KeyboardButton("📞 Contact Support")],
    ],
    resize_keyboard=True,
)


@app.on_message(filters.command("start"))
async def start_cmd(client, message):
    inline_kb = InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("🚀 Open Bingo Web App (1–200)", web_app=WebAppInfo(url=WEBAPP_URL))]
        ]
    )
    await message.reply_text(
        "Welcome to Bingo!\n"
        "• Pick boards from 1–200\n"
        "• Hold as many boards as you want (up to 400 players per room)\n"
        "• Deposit via Telebirr and submit your transaction reference in Wallet",
        reply_markup=main_menu,
    )
    await message.reply_text("Tap below to open the game:", reply_markup=inline_kb)


@app.on_message(filters.text & filters.regex("^🎮 Play Bingo$"))
async def play_bingo_btn(client, message):
    inline_kb = InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("🎮 Launch Bingo (1–200)", web_app=WebAppInfo(url=WEBAPP_URL))]
        ]
    )
    await message.reply_text("Open the Bingo Web App:", reply_markup=inline_kb)


@app.on_message(filters.text & filters.regex("^💳 Deposit \\(Telebirr\\)$"))
async def deposit_btn(client, message):
    await message.reply_text(
        "💳 Telebirr Deposit\n"
        "1. Send payment to Telebirr account (Receiver: 09XXXXXXXX)\n"
        "2. Copy your transaction reference / SMS code\n"
        "3. Open Web App > Wallet tab and submit Amount & Reference, or send it here."
    )


@app.on_message(filters.text & filters.regex("^💰 Check Balance$"))
async def balance_btn(client, message):
    await message.reply_text("💰 Open the Bingo Web App to view your current Wallet and Bonus balance.")


@app.on_message(filters.text & filters.regex("^📜 Instruction$"))
async def instruction_btn(client, message):
    await message.reply_text(
        "📜 Game Rules\n"
        "• Select boards from 1–200\n"
        "• Players can hold multiple boards as desired (subject to balance)\n"
        "• Up to 400 players per room\n"
        "• Tap BINGO! when you complete a winning line"
    )


@app.on_message(filters.text & filters.regex("^👥 Invite$"))
async def invite_btn(client, message):
    me = await client.get_me()
    bot_user = me.username or "your_bot"
    await message.reply_text(f"👥 Invite your friends:\nhttps://t.me/{bot_user}?start={message.from_user.id}")


@app.on_message(filters.text & filters.regex("^📞 Contact Support$"))
async def support_btn(client, message):
    await message.reply_text("📞 Need help? Contact support or the game admin.")


def webapp_data_filter(_, __, message):
    return bool(getattr(message, "web_app_data", None))


web_app_data_filter = filters.create(webapp_data_filter)


@app.on_message(web_app_data_filter)
async def handle_webapp_data(client, message):
    raw = message.web_app_data.data
    try:
        data = json.loads(raw)
    except Exception:
        await message.reply_text(f"Received data: {raw}")
        return

    action = data.get("action")
    if action == "start_game":
        boards = data.get("boards", [])
        stake = data.get("stake", 10)
        cost = data.get("total_cost", 0)
        await message.reply_text(
            f"🎮 Game Started\n"
f"• Boards: {boards}\n"
            f"• Stake: {stake} | Total Cost: {cost}"
        )
    elif action == "telebirr_deposit":
        amt = data.get("amount")
        ref = data.get("reference")
        await message.reply_text(
            f"💳 Telebirr Deposit Submitted\n"
            f"• Amount: {amt} ETB\n"
            f"• Reference: {ref}\n"
            f"• Status: Pending verification"
        )
    elif action == "claim_bingo":
        boards = data.get("boards", [])
        await message.reply_text(f"🎉 BINGO Claimed! Boards: {boards}")
    else:
        await message.reply_text(f"Data received: {data}")


app.run()

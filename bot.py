import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

TOKEN = "9299248164:AAHDEMIhwJBTDu5PPiobXoIgKB_w1DiWKS8"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("🎮 Join Match", callback_data="join")],
        [InlineKeyboardButton("💰 My Wallet", callback_data="wallet")],
        [InlineKeyboardButton("📋 My Matches", callback_data="my_match")],
        [InlineKeyboardButton("🏆 Leaderboard", callback_data="leaderboard")],
    ]
    await update.message.reply_text(
        "🔥 FREE FIRE TOURNAMENT BOT\n\nনিচ থেকে বেছে নাও:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.data == "join":
        await query.edit_message_text("আজকের ম্যাচ:\nMap: Bermuda\nSlot: 12/48\nJoin করতে Admin কে মেসেজ করো")
    elif query.data == "wallet":
        await query.edit_message_text("তোমার Wallet: 0 Taka")
    elif query.data == "my_match":
        await query.edit_message_text("তুমি এখনো কোনো ম্যাচে Join করো নাই")
    elif query.data == "leaderboard":
        await query.edit_message_text("🏆 Leaderboard:\n1. এখনো কেউ নাই")

import asyncio

async def main():
    await app.initialize()
    await app.start()
    await app.updater.start_polling()
    await asyncio.Event().wait()

if __name__ == "__main__":
    asyncio.run(main())

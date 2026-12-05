import os
import asyncio
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes

TOKEN = "9299248164:AAHDEMIhwJBTDu5PPiobXoIgKB_w1DiWKS8"
ADMIN_ID = 123456789
UPI_ID = "yourupi@okhdfc"

PLANS = {
    "plan_299": {"name": "Basic Plan", "price": 299},
    "plan_599": {"name": "Pro Plan", "price": 599},
    "plan_999": {"name": "Premium Plan", "price": 999},
}

user_data = {}
user_balance = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    keyboard = [
        [InlineKeyboardButton("💎 Plans", callback_data="plans")],
        [InlineKeyboardButton("💰 My Balance", callback_data="balance")],
        [InlineKeyboardButton("👥 Refer & Earn", callback_data="refer")],
        [InlineKeyboardButton("🛟 Support", callback_data="support")],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(
        f"👋 Welcome {user.first_name}!\n\nChoose an option below:",
        reply_markup=reply_markup
    )

async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data
    user_id = query.from_user.id

    if data == "plans":
        keyboard = []
        for key, plan in PLANS.items():
            keyboard.append([InlineKeyboardButton(f"{plan['name']} - Rs.{plan['price']}", callback_data=key)])
        keyboard.append([InlineKeyboardButton("⬅️ Back", callback_data="back")])
        await query.edit_message_text("💎 Select a Plan:", reply_markup=InlineKeyboardMarkup(keyboard))

    elif data == "back":
        keyboard = [
            [InlineKeyboardButton("💎 Plans", callback_data="plans")],
            [InlineKeyboardButton("💰 My Balance", callback_data="balance")],
            [InlineKeyboardButton("👥 Refer & Earn", callback_data="refer")],
            [InlineKeyboardButton("🛟 Support", callback_data="support")],
        ]
        await query.edit_message_text("👋 Welcome back!\n\nChoose an option below:", reply_markup=InlineKeyboardMarkup(keyboard))

    elif data == "balance":
        bal = user_balance.get(user_id, 0)
        await query.edit_message_text(f"💰 Your Balance: Rs.{bal}\n\nRefer friends to earn more!", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("⬅️ Back", callback_data="back")]]))

    elif data == "refer":
        await query.edit_message_text(f"👥 Refer & Earn!\n\nShare your link:\nhttps://t.me/YourBot?start={user_id}\n\nYou earn on every referral.", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("⬅️ Back", callback_data="back")]]))

    elif data == "support":
        await query.edit_message_text("🛟 Support:\nContact Admin for help.", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("⬅️ Back", callback_data="back")]]))

    elif data in PLANS:
        plan = PLANS[data]
        user_data[user_id] = data
        text = f"💎 {plan['name']}\nPrice: Rs.{plan['price']}\n\nPay to UPI: {UPI_ID}\n\nAfter payment, send screenshot here."
        keyboard = [[InlineKeyboardButton("✅ I Have Paid - Verify Payment", callback_data="verify")],
                    [InlineKeyboardButton("⬅️ Back", callback_data="plans")]]
        await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard))

    elif data == "verify":
        await query.edit_message_text("📸 Please send your payment screenshot now.")
        context.user_data["waiting_screenshot"] = True

    elif data == "leaderboard":
        await query.edit_message_text("🏆 Leaderboard coming soon!", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("⬅️ Back", callback_data="back")]]))

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if update.message.photo:
        if context.user_data.get("waiting_screenshot"):
            context.user_data["waiting_screenshot"] = False
            await update.message.reply_text("✅ Screenshot received! Admin will verify soon. Please wait.")
            try:
                await context.bot.send_photo(chat_id=ADMIN_ID, photo=update.message.photo[-1].file_id, caption=f"New Payment from {user_id}\nUser: @{update.effective_user.username}\nPlan: {user_data.get(user_id)}")
            except:
                pass
        else:
            await update.message.reply_text("Please first select a Plan and click Verify Payment.")
    else:
        await update.message.reply_text("Please send payment screenshot.")

app = Application.builder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CallbackQueryHandler(button))
app.add_handler(MessageHandler(filters.TEXT | filters.PHOTO, handle_message))

async def main():
    await app.initialize()
    await app.start()
    await app.updater.start_polling()
    await asyncio.Event().wait()

if __name__ == "__main__":
    asyncio.run(main())

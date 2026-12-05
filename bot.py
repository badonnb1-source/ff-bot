import os
from threading import Thread
from http.server import HTTPServer, BaseHTTPRequestHandler
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes

# ===== Render এর জন্য - এইটা না থাকলে In Progress এ আটকায় =====
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Bot is running!")
    def log_message(self, format, *args):
        pass

def keep_alive():
    port = int(os.environ.get("PORT", 10000))
    server = HTTPServer(("0.0.0.0", port), Handler)
    Thread(target=server.serve_forever, daemon=True).start()

keep_alive()

# ===== Config - Render Environment থেকে আসবে =====
TOKEN = os.environ.get("BOT_TOKEN")
ADMIN_ID = int(os.environ.get("ADMIN_ID", "0"))

# ===== মেনু =====
def main_menu():
    keyboard = [
        [InlineKeyboardButton("💎 Plans", callback_data="plans")],
        [InlineKeyboardButton("💰 My Balance", callback_data="balance")],
        [InlineKeyboardButton("👥 Refer & Earn", callback_data="refer")],
        [InlineKeyboardButton("🛟 Support", callback_data="support")],
    ]
    return InlineKeyboardMarkup(keyboard)

def plans_menu():
    keyboard = [
        [InlineKeyboardButton("Basic - 299 Tk", callback_data="buy_basic")],
        [InlineKeyboardButton("Pro - 599 Tk", callback_data="buy_pro")],
        [InlineKeyboardButton("Premium - 999 Tk", callback_data="buy_premium")],
        [InlineKeyboardButton("🔙 Back", callback_data="back")],
    ]
    return InlineKeyboardMarkup(keyboard)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Welcome!\n\nনিচ থেকে একটা অপশন বেছে নাও:",
        reply_markup=main_menu()
    )

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data

    if data == "plans":
        await query.edit_message_text("💎 প্ল্যান বেছে নাও:", reply_markup=plans_menu())

    elif data == "back":
        await query.edit_message_text("👋 Welcome!\n\nনিচ থেকে একটা অপশন বেছে নাও:", reply_markup=main_menu())

    elif data == "balance":
        await query.edit_message_text("💰 তোমার ব্যালেন্স: 0 Tk", reply_markup=main_menu())

    elif data == "refer":
        bot_username = (await context.bot.get_me()).username
        await query.edit_message_text(
            f"👥 তোমার রেফার লিংক:\nhttps://t.me/{bot_username}?start={query.from_user.id}",
            reply_markup=main_menu()
        )

    elif data == "support":
        await query.edit_message_text("🛟 Support এর জন্য মেসেজ করো: @তোমার_ইউজারনেম", reply_markup=main_menu())

    elif data.startswith("buy_"):
        plan = data.replace("buy_", "").upper()
        context.user_data["plan"] = plan
        await query.edit_message_text(
            f"✅ তুমি {plan} প্ল্যান বেছে নিছো।\n\nএখন পেমেন্ট করে স্ক্রিনশট পাঠাও।\n\nবিকাশ / নগদ নম্বর: 01XXXXXXXXX"
        )

async def photo_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.message.from_user
    plan = context.user_data.get("plan", "Unknown")
    caption = f"🧾 নতুন পেমেন্ট!\n\n👤 User: @{user.username}\n🆔 ID: {user.id}\n📦 Plan: {plan}"
    if ADMIN_ID != 0:
        await context.bot.send_photo(chat_id=ADMIN_ID, photo=update.message.photo[-1].file_id, caption=caption)
    await update.message.reply_text("✅ স্ক্রিনশট পাঠানো হইছে! এডমিন চেক করে Approve করবে।")

def main():
    if not TOKEN:
        print("ERROR: BOT_TOKEN পাওয়া যায় নাই! Render Environment এ বসাও")
        return
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler(filters.PHOTO, photo_handler))
    print("Bot Started...")
    app.run_polling()

if __name__ == "__main__":
    main()

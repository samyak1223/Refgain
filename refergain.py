from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes
import logging

# 🔹 BOT CONFIG
TOKEN = "8429251072:AAH_5ltjcpHK9xmIwXl-gYOZnZZC_z1X3Gs"
BOT_USERNAME = "RefGainBot"
REF_BONUS = 5
MIN_WITHDRAW = 50

# 🔹 Data store
users = {}

# 🔹 Logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)

# 🔹 Start Command
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    referrer = None

    # Referral check
    if context.args:
        try:
            referrer = int(context.args[0])
        except ValueError:
            pass

    if user_id not in users:
        users[user_id] = {"balance": 0, "refs": []}

        if referrer and referrer != user_id and referrer in users:
            users[referrer]["balance"] += REF_BONUS
            users[referrer]["refs"].append(user_id)

    await show_main_menu(update, context)

# 🔹 Main Menu
async def show_main_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("💰 Balance", callback_data="balance"), InlineKeyboardButton("👥 Referrals", callback_data="referrals")],
        [InlineKeyboardButton("💸 Withdraw", callback_data="withdraw"), InlineKeyboardButton("📜 How to Earn", callback_data="howto")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    if update.callback_query:
        await update.callback_query.edit_message_text("🏠 Main Menu:", reply_markup=reply_markup)
    else:
        await update.message.reply_text("🏠 Main Menu:", reply_markup=reply_markup)

# 🔹 Button Handler
async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user_id = query.from_user.id
    await query.answer()

    if query.data == "balance":
        balance = users.get(user_id, {}).get("balance", 0)
        await query.edit_message_text(f"💰 Your Balance: ₹{balance}", reply_markup=back_button())

    elif query.data == "referrals":
        ref_link = f"https://t.me/{BOT_USERNAME}?start={user_id}"
        refs_count = len(users.get(user_id, {}).get("refs", []))
        await query.edit_message_text(f"👥 Your Referrals: {refs_count}\n🔗 Referral Link:\n{ref_link}", reply_markup=back_button())

    elif query.data == "withdraw":
        balance = users.get(user_id, {}).get("balance", 0)
        if balance >= MIN_WITHDRAW:
            await query.edit_message_text(f"✅ You can withdraw ₹{balance}. Contact admin.", reply_markup=back_button())
        else:
            await query.edit_message_text(f"❌ Minimum withdrawal is ₹{MIN_WITHDRAW}.", reply_markup=back_button())

    elif query.data == "howto":
        await query.edit_message_text("📜 Invite friends using your referral link.\nEarn ₹5 per referral.\nWithdraw when balance ≥ ₹50.", reply_markup=back_button())

    elif query.data == "back":
        await show_main_menu(update, context)

# 🔹 Back Button
def back_button():
    return InlineKeyboardMarkup([[InlineKeyboardButton("⬅ Back", callback_data="back")]])

# 🔹 Main
app = ApplicationBuilder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CallbackQueryHandler(button_handler))

print("🤖 Bot is running...")
app.run_polling()
import os
import asyncio
from dotenv import load_dotenv
from telegram import Update, Message
from telegram.ext import Application, MessageHandler, filters, ContextTypes

# ---------------- Load environment ----------------
load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID"))

# Dictionary: admin reply mapping (user_id <-> message_id)
user_message_map = {}

# ---------------- Forward user messages to admin ----------------
async def forward_to_admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message:
        return

    user = update.message.from_user
    msg_text = update.message.text or "<non-text message>"

    try:
        # Forward message to admin
        sent: Message = await context.bot.send_message(
            chat_id=ADMIN_ID,
            text=f"📩 Message from {user.first_name} (@{user.username} | ID: {user.id}):\n{msg_text}"
        )

        # Map admin message -> user id
        user_message_map[sent.message_id] = user.id

        print(f"✅ Forwarded message from {user.first_name}")

    except Exception as e:
        print(f"⚠ Failed to forward message: {e}")

# ---------------- Handle admin reply ----------------
async def handle_admin_reply(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or update.effective_user.id != ADMIN_ID:
        return

    # Check if reply is to a forwarded message
    if update.message.reply_to_message and update.message.reply_to_message.message_id in user_message_map:
        target_user_id = user_message_map[update.message.reply_to_message.message_id]
        reply_text = update.message.text or "<non-text reply>"

        try:
            await context.bot.send_message(
                chat_id=target_user_id,
                text=f"👨‍💻 Admin: {reply_text}"
            )
            print(f"📤 Admin reply sent to {target_user_id}")
        except Exception as e:
            print(f"⚠ Failed to send admin reply: {e}")

# ---------------- Build the bot ----------------
app = Application.builder().token(BOT_TOKEN).build()

# User -> Forward to Admin
app.add_handler(MessageHandler(filters.ALL & ~filters.User(user_id=ADMIN_ID), forward_to_admin))

# Admin -> Reply to User
app.add_handler(MessageHandler(filters.ALL & filters.User(user_id=ADMIN_ID), handle_admin_reply))

# ---------------- Run the bot ----------------
if __name__ == "__main__":
    print("🚀 Telegram Admin Bot is running...")
    app.run_polling(poll_interval=1.0, timeout=60)

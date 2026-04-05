"""
Telegram Premium Post Formatter Bot
লাইব্রেরি: python-telegram-bot v20+
হোস্টিং: Render (Webhook mode)

ইনস্টল:
    pip install python-telegram-bot fastapi uvicorn

.env ফাইলে রাখো:
    BOT_TOKEN=your_token_here
    WEBHOOK_URL=https://your-app.onrender.com
"""

import os
import re
import logging
import html
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)
from telegram.constants import ParseMode

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# কনফিগারেশন
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
BOT_TOKEN = os.environ.get("BOT_TOKEN", "YOUR_BOT_TOKEN_HERE")
WEBHOOK_URL = os.environ.get("WEBHOOK_URL", "")  # Render এ deploy করলে দরকার হবে
PORT = int(os.environ.get("PORT", 8443))

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Premium Format করার ফাংশন
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
def convert_to_premium_html(text: str) -> str:
    """
    ইনপুট টেক্সট থেকে <tg-emoji>, <code>, #TAG ইত্যাদি
    চিনে HTML ফরম্যাটে সুন্দর করে সাজায়।
    """

    # ইতিমধ্যে tg-emoji ট্যাগ থাকলে সেগুলো রাখো
    # <code> ট্যাগ থাকলে সেগুলো রাখো
    # #HASHTAG গুলো bold করো

    # #TAG → <b>#TAG</b>
    text = re.sub(r'(#\w+)', r'<b>\1</b>', text)

    # plain text এ যদি emoji-id থাকে কিন্তু ট্যাগ না থাকে, রেখে দাও
    # সব ঠিকঠাক থাকলে সরাসরি রিটার্ন
    return text.strip()


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# /start কমান্ড
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "👋 <b>স্বাগতম!</b>\n\n"
        "✨ তোমার পোস্টের লেখা পাঠাও — আমি সেটা <b>প্রিমিয়াম ফরম্যাটে</b> বদলে দেব!\n\n"
        "📌 <b>উদাহরণ ইনপুট:</b>\n"
        "<code>"
        "&lt;tg-emoji emoji-id=\"5222165617544542414\"&gt;🇩🇪&lt;/tg-emoji&gt; "
        "#DE "
        "&lt;tg-emoji emoji-id=\"5319160079465857105\"&gt;📷&lt;/tg-emoji&gt; "
        "&lt;code&gt;49155SHARK010&lt;/code&gt;"
        "</code>\n\n"
        "⬆️ এরকম লেখা পাঠাও, আমি প্রিমিয়াম পোস্ট বানিয়ে দেব! 🚀",
        parse_mode=ParseMode.HTML,
    )


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# মেসেজ হ্যান্ডলার — প্রিমিয়াম ফরম্যাট করো
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
async def format_post(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_text = update.message.text

    if not user_text:
        await update.message.reply_text("⚠️ কোনো টেক্সট পাইনি!")
        return

    # Premium HTML ফরম্যাট তৈরি করো
    formatted = convert_to_premium_html(user_text)

    # ফরম্যাট করা মেসেজ পাঠাও
    try:
        await update.message.reply_text(
            "✅ <b>তোমার প্রিমিয়াম পোস্ট:</b>\n\n" + formatted,
            parse_mode=ParseMode.HTML,
        )
    except Exception as e:
        logger.error(f"Parse error: {e}")
        await update.message.reply_text(
            f"⚠️ ফরম্যাট করতে সমস্যা হয়েছে।\n\nError: {e}"
        )


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# মেইন ফাংশন
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
def main() -> None:
    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, format_post))

    if WEBHOOK_URL:
        # ━━ Render / Production মোড ━━
        print(f"🌐 Webhook মোডে চালু হচ্ছে: {WEBHOOK_URL}")
        app.run_webhook(
            listen="0.0.0.0",
            port=PORT,
            webhook_url=f"{WEBHOOK_URL}/webhook",
            url_path="webhook",
        )
    else:
        # ━━ Local / Polling মোড ━━
        print("🤖 Polling মোডে চালু হয়েছে! থামাতে Ctrl+C চাপো।")
        app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()

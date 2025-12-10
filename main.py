import json
import os
import time
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    ContextTypes,
    CommandHandler,
    MessageHandler,
    filters,
)

# 🔴 TOKENINGNI SHU YERGA QO‘Y
BOT_TOKEN = "8405478037:AAEVkKvkTB4O1JggBfiTZGUrmd694Cdid3Q"

# 🔴 ADMIN ID (o‘zingni telegram ID)
ADMIN_ID = 6437173748

DATA_FILE = "codes.json"


def load_mappings():
    if not os.path.exists(DATA_FILE):
        return {}
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_mappings():
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(mappings, f, indent=4)


mappings = load_mappings()


def is_admin(user_id):
    return user_id == ADMIN_ID


# ✅ /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🎬 Salom!\n\n"
        "Kino kodini yuboring, men kinoni tashlab beraman.\n\n"
        "Masalan:\n"
        "1234"
    )


# ✅ ADMIN UCHUN /addcode
async def addcode(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    if not is_admin(user_id):
        await update.message.reply_text("❌ Siz admin emassiz.")
        return

    try:
        _, code, file_id = update.message.text.split()
    except:
        await update.message.reply_text(
            "❌ Noto‘g‘ri format!\n\n"
            "To‘g‘ri:\n"
            "/addcode 1234 AABBCCDDEEFF"
        )
        return

    mappings[code] = file_id
    save_mappings()

    await update.message.reply_text(f"✅ Kod saqlandi: {code}")


# ✅ ODDIY FOYDALANUVCHI KOD YOZSA
async def send_movie(update: Update, context: ContextTypes.DEFAULT_TYPE):
    code = update.message.text.strip()

    if code not in mappings:
        await update.message.reply_text("❌ Bunday kod topilmadi.")
        return

    file_id = mappings[code]

    caption_text = (
        "🎬 Kino tayyor!\n\n"
        f"📌 Kino kodi: {code}\n"
        "✅ Bizning bot: @Kinoinsta_n1_bot\n"
        "👤 Do‘stlaringizga ulashing!"
    )

    await update.message.reply_video(
        video=file_id,
        caption=caption_text
    )


# ✅ KANALDAN AVTOMATIK KOD OLISH
async def channel_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.channel_post

    if not msg:
        return

    if not msg.video or not msg.caption:
        return

    text = msg.caption.lower()

    if "kino kodi:" not in text:
        return

    try:
        code = text.split("kino kodi:")[1].strip()
        file_id = msg.video.file_id

        mappings[code] = file_id
        save_mappings()

        print(f"✅ Kanal orqali saqlandi: {code}")
    except:
        pass


# ============================
# 🔥 24/7 AUTO RESTART QISMI 🔥
# ============================
def run_bot_forever():
    while True:
        try:
            print("🔵 Bot ishga tushmoqda...")
            app = ApplicationBuilder().token(BOT_TOKEN).build()

            app.add_handler(CommandHandler("start", start))
            app.add_handler(CommandHandler("addcode", addcode))

            app.add_handler(
                MessageHandler(filters.TEXT & ~filters.COMMAND, send_movie)
            )

            app.add_handler(
                MessageHandler(filters.ChatType.CHANNEL, channel_handler)
            )

            print("🟢 Bot online, ishlayapti...")
            app.run_polling()

        except Exception as e:
            print(f"🔴 Xatolik: {e}")
            print("🟡 5 soniyadan so‘ng qayta yoqilmoqda...")
            time.sleep(5)


# START
if __name__ == "__main__":
    run_bot_forever()
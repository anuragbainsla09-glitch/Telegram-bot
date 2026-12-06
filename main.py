import os
import asyncio
import yt_dlp
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters

TOKEN = os.getenv("BOT_TOKEN")
DOWNLOAD_DIR = "downloads"
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Bhai link bhej de 🔥\nMain video nikal ke bhej dunga.")

async def download_video(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = update.message.text.strip()
    if "http" not in url:
        await update.message.reply_text("Bhai sahi link bhej yaar.")
        return
    msg = await update.message.reply_text("Downloading... Ruk ja thoda ⏳")
    ydl_opts = {
        'format': 'mp4[filesize<50M]/best[filesize<50M]',
        'outtmpl': f'{DOWNLOAD_DIR}/%(id)s.%(ext)s',
        'noplaylist': True,
        'quiet': True,
    }
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            file_path = ydl.prepare_filename(info)
        if os.path.getsize(file_path) > 50 * 1024 * 1024:
            await msg.edit_text("Bhai ye video 50MB se badi hai.")
            os.remove(file_path)
            return
        await msg.edit_text("Upload kar raha hu... 📤")
        with open(file_path, 'rb') as video:
            await update.message.reply_video(video=video, caption=f"Ho gaya bhai ✅\n{info.get('title','')}")
        os.remove(file_path)
        await msg.delete()
    except Exception as e:
        print(f"Error: {e}")
        await msg.edit_text("Ho nahi paya bhai 😔\nLink private hai ya video badi hai.")

async def main():
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, download_video))
    print("Bot chal gaya...")
    await app.run_polling()

if __name__ == '__main__':
    asyncio.run(main())

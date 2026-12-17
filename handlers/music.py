from telegram import Update
from telegram.ext import ContextTypes
from keyboards import kb_music, kb_back
from text_utils import bold


async def cmd_song(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        f"🎵 {bold('MUSIC CENTER')}\n\n"
        f"iTunes se song search karo — preview + official link milega.\n"
        f"Koi bhi feature choose karo:",
        reply_markup=kb_music(),
    )


async def handle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    if q.data == "music:search":
        context.user_data["flow"] = "music_search"
        await q.message.reply_text("🎤 Song ka naam likho:")
    elif q.data == "music:trending":
        context.user_data["flow"] = "music_search"
        await q.message.reply_text("🔥 Trending — koi genre ya artist likho:")
    elif q.data == "music:mood":
        await q.message.reply_text(
            "🎭 Mood ke hisaab se search karo:\n"
            "• love songs\n• sad songs\n• party songs\n• motivational songs\n\n"
            "Koi mood likho:"
        )
        context.user_data["flow"] = "music_search"

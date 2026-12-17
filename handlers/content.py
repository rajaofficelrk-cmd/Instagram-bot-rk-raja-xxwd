from telegram import Update
from telegram.ext import ContextTypes
from keyboards import kb_content, kb_instagram, kb_back, kb_media
from text_utils import bold
from ai_client import chat

CONTENT_PROMPTS = {
    "yt": "Write an SEO-optimized YouTube video description for topic: ",
    "ig": "Write 3 catchy Instagram captions with emojis for: ",
    "fb": "Write an engaging Facebook post for: ",
    "tg": "Write a Telegram post (with emojis and formatting) about: ",
    "game": "Write an exciting gaming video description for: ",
    "reels": "Give 5 viral Reels ideas for: ",
    "viral": "Give 5 viral-style titles for a video about: ",
    "hashtags": "Give 20 best hashtags for: ",
    "bio": "Write 3 attractive Instagram bios for: ",
    "biz": "Write a professional business description for: ",
}


async def cmd_caption(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["flow"] = "content_generate"
    context.user_data["content_kind"] = "ig"
    await update.message.reply_text("📸 Kis cheez ke liye caption chahiye? Topic likho:")


async def cmd_bio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["flow"] = "content_generate"
    context.user_data["content_kind"] = "bio"
    await update.message.reply_text("👤 Kis type ka bio chahiye? (e.g. 'gamer', 'photographer')")


async def cmd_instagram(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        f"📸 {bold('INSTAGRAM TOOLS')}\n\nKya karna hai?",
        reply_markup=kb_instagram(),
    )


async def cmd_media(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        f"🎬 {bold('MEDIA CENTER')}\n\nKya karna hai?",
        reply_markup=kb_media(),
    )


async def generate_content(update: Update, context: ContextTypes.DEFAULT_TYPE, kind: str, topic: str):
    prompt = CONTENT_PROMPTS.get(kind, CONTENT_PROMPTS["ig"]) + topic
    await update.message.reply_text("✍️ Likha ja raha hai...")

    try:
        reply = await chat("You are a professional content writer.", [
            {"role": "user", "content": prompt}
        ], max_tokens=600)
        await update.message.reply_text(reply, reply_markup=kb_back("menu:content"))
    except Exception as e:
        await update.message.reply_text(f"❌ Error: {str(e)[:200]}")


async def handle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    data = q.data

    if data.startswith("content:"):
        kind = data.split(":")[-1]
        context.user_data["flow"] = "content_generate"
        context.user_data["content_kind"] = kind
        await q.message.reply_text(f"✍️ Topic ya keyword bhejo ({kind}):")
    elif data == "ig:preview":
        context.user_data["flow"] = "ig_preview"
        await q.message.reply_text("🔗 Instagram post/reel URL bhejo:")
    elif data == "ig:image":
        context.user_data["flow"] = "media_image"
        await q.message.reply_text("🎨 Image prompt bhejo (English mein best):")
    elif data == "ig:ideas":
        context.user_data["flow"] = "content_generate"
        context.user_data["content_kind"] = "reels"
        await q.message.reply_text("💡 Kis niche ke content ideas chahiye?")
    elif data == "media:image":
        context.user_data["flow"] = "media_image"
        await q.message.reply_text("🎨 Image prompt bhejo:")
    elif data == "media:sticker":
        await q.message.reply_text("🎭 Stickers Telegram built-in hote hain. Emoji bhejo sticker aayega!")
    elif data == "media:file":
        await q.message.reply_text("📄 File bhejo — main acknowledge karunga. (File upload is enabled.)")
    elif data == "media:voice":
        await q.message.reply_text("🎙️ Voice message bhejo — main transcribe karke reply karunga.")

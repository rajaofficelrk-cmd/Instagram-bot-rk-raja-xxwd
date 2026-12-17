import os
import tempfile
from telegram import Update
from telegram.ext import ContextTypes
from keyboards import kb_voice, kb_back
from text_utils import bold
from ai_client import transcribe_voice, chat, personality_prompt
from database import get_user, ai_remaining, ai_bump, get_conversation, set_conversation


async def cmd_voice(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        f"🎙️ {bold('VOICE AI')}\n\n"
        f"Options:\n"
        f"• Voice bhejo → main transcribe karke reply karunga\n"
        f"• Text → Voice convert karo",
        reply_markup=kb_voice(),
    )


async def handle_voice(update: Update, context: ContextTypes.DEFAULT_TYPE):
    u = update.effective_user
    if ai_remaining(u.id) <= 0:
        await update.message.reply_text("⚠️ AI limit khatam.")
        return

    await update.message.reply_text("🎧 Sun raha hoon...")

    try:
        voice = update.message.voice or update.message.audio
        file = await context.bot.get_file(voice.file_id)

        with tempfile.NamedTemporaryFile(suffix=".ogg", delete=False) as f:
            path = f.name
        await file.download_to_drive(path)

        try:
            text = await transcribe_voice(path)
        finally:
            os.unlink(path)

        await update.message.reply_text(f"📝 You said: {text}")

        # Generate AI response
        user = get_user(u.id)
        system = personality_prompt(user["ai_personality"])
        conv = get_conversation(u.id)
        conv.append({"role": "user", "content": text})

        reply = await chat(system, conv)
        conv.append({"role": "assistant", "content": reply})
        set_conversation(u.id, conv)
        ai_bump(u.id)

        await update.message.reply_text(f"🤖 {reply}")

    except Exception as e:
        await update.message.reply_text(f"❌ Voice processing failed: {str(e)[:200]}")


async def handle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    if q.data == "voice:tts":
        context.user_data["flow"] = "voice_tts"
        await q.message.reply_text("✍️ Jo bolna hai woh likho (Hindi/English):")
    elif q.data == "voice:stt":
        await q.message.reply_text("🎤 Voice message bhejo — transcribe karke reply dunga.")

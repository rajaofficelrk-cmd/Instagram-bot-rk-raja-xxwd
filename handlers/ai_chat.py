from telegram import Update
from telegram.ext import ContextTypes
from database import (
    ensure_user, get_user, ai_remaining, ai_bump,
    get_conversation, set_conversation, clear_conversation,
    update_user, is_banned
)
from keyboards import kb_ai_personalities, kb_back
from ai_client import chat, personality_prompt
from text_utils import bold


async def cmd_ai(update: Update, context: ContextTypes.DEFAULT_TYPE):
    u = update.effective_user
    ensure_user(u.id, u.username or "", u.first_name or "")
    user = get_user(u.id)

    txt = (
        f"🤖 {bold('AI CHAT')}\n\n"
        f"Personality: {user['ai_personality']}\n"
        f"Remaining today: {ai_remaining(u.id)}\n\n"
        f"Just send me any message and I'll respond like a real human. "
        f"Change personality below if you want."
    )
    await update.message.reply_text(txt, reply_markup=kb_ai_personalities())


async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    u = update.effective_user
    ensure_user(u.id, u.username or "", u.first_name or "")

    if is_banned(u.id):
        await update.message.reply_text("🚫 You are banned from using this bot.")
        return

    # Feedback mode?
    if context.user_data.get("awaiting_feedback"):
        from database import add_feedback
        add_feedback(u.id, update.message.text)
        context.user_data["awaiting_feedback"] = False
        await update.message.reply_text("✅ Feedback bhej diya. Thanks!")
        return

    # Any pending input flow?
    if context.user_data.get("flow"):
        flow = context.user_data["flow"]
        text = update.message.text.strip()
        if flow == "ig_preview":
            await _handle_ig_preview(update, context, text)
        elif flow == "music_search":
            await _handle_music_search(update, context, text)
        elif flow == "voice_tts":
            await _handle_voice_tts(update, context, text)
        elif flow == "vip_redeem":
            await _handle_vip_redeem(update, context, text)
        elif flow == "ai_custom":
            await _handle_ai_custom(update, context, text)
        elif flow == "content_generate":
            await _handle_content_generate(update, context, text)
        elif flow == "media_image":
            await _handle_media_image(update, context, text)
        elif flow == "admin_broadcast":
            await _handle_admin_broadcast(update, context, text)
        context.user_data["flow"] = None
        return

    # Default: AI chat
    await _ai_respond(update, context, update.message.text)


async def _ai_respond(update: Update, context: ContextTypes.DEFAULT_TYPE, text: str):
    u = update.effective_user

    if ai_remaining(u.id) <= 0:
        await update.message.reply_text(
            "⚠️ Aaj ka AI limit khatam ho gaya.\n"
            "Kal wapas try karo ya VIP membership lo — /vip"
        )
        return

    user = get_user(u.id)
    system = personality_prompt(user["ai_personality"])

    # Context + new message
    conv = get_conversation(u.id)
    conv.append({"role": "user", "content": text})

    # Typing indicator
    try:
        await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="typing")
    except Exception:
        pass

    try:
        reply = await chat(system, conv)
    except Exception as e:
        await update.message.reply_text(
            f"❌ AI error: {str(e)[:200]}\n\n"
            f"Check karo: .env me GROQ_API_KEY set hai kya?"
        )
        return

    conv.append({"role": "assistant", "content": reply})
    set_conversation(u.id, conv)
    ai_bump(u.id)

    await update.message.reply_text(reply)


async def _handle_ai_custom(update, context, text):
    await update.message.reply_text("✅ Personality updated: " + text)


async def _handle_ig_preview(update, context, url):
    import httpx
    if "instagram.com" not in url:
        await update.message.reply_text("❌ Valid Instagram link do.")
        return
    await update.message.reply_text("🔍 Link check kar raha hoon...")
    try:
        async with httpx.AsyncClient(timeout=20) as client:
            r = await client.get(
                url,
                headers={"User-Agent": "Mozilla/5.0"},
                follow_redirects=True,
            )
        title = "Instagram Post"
        desc = ""
        if "og:title" in r.text:
            import re
            m = re.search(r'<meta property="og:title" content="([^"]+)"', r.text)
            if m: title = m.group(1)
        if "og:description" in r.text:
            import re
            m = re.search(r'<meta property="og:description" content="([^"]+)"', r.text)
            if m: desc = m.group(1)

        txt = (
            f"📸 {bold('Instagram Preview')}\n\n"
            f"🔗 {url}\n\n"
            f"📝 Title: {title[:100]}\n"
            f"💬 Desc: {desc[:200]}"
        )
        await update.message.reply_text(txt, reply_markup=kb_back())
    except Exception as e:
        await update.message.reply_text(f"❌ Preview failed: {str(e)[:150]}")


async def _handle_music_search(update, context, query):
    from music_api import search_songs
    await update.message.reply_text(f"🔍 Searching: {query}...")
    try:
        results = await search_songs(query, limit=5)
    except Exception as e:
        await update.message.reply_text(f"❌ Search failed: {e}")
        return
    if not results:
        await update.message.reply_text("😕 Koi song nahi mila.")
        return
    for i, s in enumerate(results, 1):
        txt = (
            f"🎵 {bold(s['title'])}\n"
            f"🎤 {s['artist']}\n"
            f"💿 {s['album']}\n"
            f"🔗 {s['link']}\n"
            f"▶️ {s['preview'] or 'No preview'}"
        )
        if s["preview"]:
            try:
                await update.message.reply_audio(
                    audio=s["preview"],
                    caption=txt,
                    title=s["title"],
                    performer=s["artist"],
                )
            except Exception:
                await update.message.reply_text(txt)
        else:
            await update.message.reply_text(txt)


async def _handle_voice_tts(update, context, text):
    from gtts import gTTS
    import tempfile, os
    try:
        tts = gTTS(text=text, lang="hi")
        with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as f:
            path = f.name
        tts.save(path)
        with open(path, "rb") as f:
            await update.message.reply_voice(voice=f)
        os.unlink(path)
    except Exception as e:
        await update.message.reply_text(f"❌ TTS error: {e}")


async def _handle_vip_redeem(update, context, code):
    from database import redeem_vip_code
    days = redeem_vip_code(update.effective_user.id, code.strip().upper())
    if days:
        await update.message.reply_text(f"🎉 VIP activated for {days} days!")
    else:
        await update.message.reply_text("❌ Invalid ya already used code.")


async def _handle_content_generate(update, context, text):
    from handlers.content import generate_content
    kind = context.user_data.get("content_kind", "ig")
    await generate_content(update, context, kind, text)


async def _handle_media_image(update, context, prompt):
    from urllib.parse import quote
    import httpx
    await update.message.reply_text("🎨 Image generate kar raha hoon...")
    url = f"https://image.pollinations.ai/prompt/{quote(prompt)}?width=1024&height=1024&nologo=true"
    try:
        async with httpx.AsyncClient(timeout=120) as client:
            r = await client.get(url)
        if r.status_code == 200:
            await update.message.reply_photo(photo=r.content, caption=f"🎨 {prompt[:200]}")
        else:
            await update.message.reply_text(f"❌ Image failed: {r.status_code}")
    except Exception as e:
        await update.message.reply_text(f"❌ Error: {e}")


async def _handle_admin_broadcast(update, context, text):
    u = update.effective_user
    if not config.is_admin(u.id):
        await update.message.reply_text("🚫 Not admin.")
        return
    from database import get_all_users, add_admin_log
    users = get_all_users()
    sent = 0
    for usr in users:
        try:
            await context.bot.send_message(chat_id=usr["uid"], text=f"📢 {text}")
            sent += 1
        except Exception:
            pass
    add_admin_log(u.id, "broadcast", f"{sent}/{len(users)}")
    await update.message.reply_text(f"✅ Broadcast sent to {sent}/{len(users)} users.")

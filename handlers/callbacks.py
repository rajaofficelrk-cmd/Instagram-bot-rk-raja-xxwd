from telegram import Update
from telegram.ext import ContextTypes
from keyboards import (
    kb_main, kb_settings, kb_lang, kb_vip, kb_content,
    kb_instagram, kb_media, kb_music, kb_voice, kb_fun,
    kb_ai_personalities, kb_admin, kb_back
)
from text_utils import bold
from database import (
    update_user, clear_conversation, get_user, is_vip,
    ai_remaining, get_all_users
)


async def handle(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()

    data = q.data
    u = update.effective_user

    # ---- Route to specific handlers ----
    if data.startswith("shayari:"):
        from handlers import shayari
        await shayari.handle_callback(update, context)
        return
    if data.startswith("music:"):
        from handlers import music
        await music.handle_callback(update, context)
        return
    if data.startswith("fun:"):
        from handlers import fun
        await fun.handle_callback(update, context)
        return
    if data.startswith("content:") or data.startswith("ig:") or data.startswith("media:"):
        from handlers import content
        await content.handle_callback(update, context)
        return
    if data.startswith("voice:"):
        from handlers import voice
        await voice.handle_callback(update, context)
        return
    if data.startswith("admin:"):
        from handlers import admin
        await admin.handle_callback(update, context)
        return
    if data.startswith("ai:"):
        await _handle_ai_callback(update, context)
        return
    if data.startswith("vip:"):
        await _handle_vip_callback(update, context)
        return
    if data.startswith("set:"):
        await _handle_settings_callback(update, context)
        return
    if data.startswith("menu:"):
        await _handle_menu_nav(update, context)
        return


async def _handle_ai_callback(update, context):
    q = update.callback_query
    u = update.effective_user
    data = q.data

    if data == "ai:reset":
        clear_conversation(u.id)
        await q.message.reply_text("🧹 Conversation clear ho gayi. Naye se baat karo!")
        return

    if data.startswith("ai:p:"):
        p = data.split(":")[-1]
        update_user(u.id, ai_personality=p)
        await q.message.reply_text(
            f"✅ Personality: {bold(p)}\n\nAb baat karo!"
        )


async def _handle_vip_callback(update, context):
    q = update.callback_query
    u = update.effective_user
    data = q.data

    if data == "vip:redeem":
        context.user_data["flow"] = "vip_redeem"
        await q.message.reply_text("🎟️ Redeem code bhejo:")
    elif data == "vip:status":
        user = get_user(u.id)
        status = "👑 Active" if is_vip(u.id) else "🆓 Free"
        expiry = user["vip_expiry"][:10] if user["vip_expiry"] else "—"
        txt = (
            f"👑 {bold('VIP Status')}\n\n"
            f"Status: {status}\n"
            f"Expiry: {expiry}\n"
            f"AI Left: {ai_remaining(u.id)}"
        )
        await q.message.reply_text(txt, reply_markup=kb_back("menu:vip"))


async def _handle_settings_callback(update, context):
    q = update.callback_query
    u = update.effective_user
    data = q.data

    if data == "set:lang":
        await q.message.reply_text("🌐 Language choose karo:", reply_markup=kb_lang())
    elif data.startswith("set:lang:"):
        lang = data.split(":")[-1]
        update_user(u.id, language=lang)
        await q.message.reply_text(f"✅ Language: {lang}")
    elif data == "set:ai_p":
        await q.message.reply_text("🎭 AI Personality:", reply_markup=kb_ai_personalities())
    elif data == "set:clear_chat":
        clear_conversation(u.id)
        await q.message.reply_text("🧹 Chat history clear ho gayi.")
    elif data == "set:delete_data":
        update_user(u.id, conversation="[]", ai_used_today=0)
        await q.message.reply_text("🗑️ Data reset ho gaya (account remain).")
    elif data == "set:usage":
        user = get_user(u.id)
        txt = (
            f"📊 {bold('USAGE')}\n\n"
            f"AI Used Today: {user['ai_used_today']}\n"
            f"AI Left: {ai_remaining(u.id)}\n"
            f"Points: {user['points']}"
        )
        await q.message.reply_text(txt, reply_markup=kb_back("menu:settings"))


async def _handle_menu_nav(update, context):
    q = update.callback_query
    data = q.data

    if data == "menu:home":
        await q.message.reply_text(
            f"🏠 {bold('Main Menu')}",
            reply_markup=kb_main(),
        )
    elif data == "menu:ai":
        from database import get_user
        user = get_user(update.effective_user.id)
        await q.message.reply_text(
            f"🤖 {bold('AI Chat')}\n\nPersonality: {user['ai_personality']}\n"
            f"Any message bhejo — main reply karunga!",
            reply_markup=kb_ai_personalities(),
        )
    elif data == "menu:shayari":
        from keyboards import kb_shayari_categories
        await q.message.reply_text(
            f"📝 {bold('Shayari Studio')}\n\nCategory choose karo:",
            reply_markup=kb_shayari_categories(),
        )
    elif data == "menu:music":
        await q.message.reply_text(
            f"🎵 {bold('Music Center')}", reply_markup=kb_music()
        )
    elif data == "menu:media":
        await q.message.reply_text(
            f"🎬 {bold('Media Center')}", reply_markup=kb_media()
        )
    elif data == "menu:instagram":
        await q.message.reply_text(
            f"📸 {bold('Instagram Tools')}", reply_markup=kb_instagram()
        )
    elif data == "menu:content":
        await q.message.reply_text(
            f"✨ {bold('Content Studio')}", reply_markup=kb_content()
        )
    elif data == "menu:voice":
        await q.message.reply_text(
            f"🎙️ {bold('Voice AI')}", reply_markup=kb_voice()
        )
    elif data == "menu:fun":
        await q.message.reply_text(
            f"🎭 {bold('Fun & Entertainment')}", reply_markup=kb_fun()
        )
    elif data == "menu:vip":
        await q.message.reply_text(
            f"👑 {bold('VIP Membership')}", reply_markup=kb_vip()
        )
    elif data == "menu:referral":
        from handlers.core import cmd_referral
        await q.message.reply_text("🔗 Referral info /referral command se milta hai.")
    elif data == "menu:settings":
        await q.message.reply_text(
            f"⚙️ {bold('Settings')}", reply_markup=kb_settings()
        )
    elif data == "menu:help":
        from handlers.core import cmd_help
        await q.message.reply_text(
            "📖 /help command se full help milta hai."
        )
    elif data == "menu:profile":
        await q.message.reply_text("👤 /profile command try karo.")
    elif data == "menu:admin":
        from config import config
        if config.is_admin(update.effective_user.id):
            await q.message.reply_text(
                f"👑 {bold('Admin Panel')}", reply_markup=kb_admin()
      )

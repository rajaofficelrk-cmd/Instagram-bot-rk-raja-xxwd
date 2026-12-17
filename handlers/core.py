from telegram import Update
from telegram.ext import ContextTypes
from config import config
from database import (
    ensure_user, get_user, count_users, count_vip, ai_remaining,
    is_vip, referral_count, clear_conversation, update_user, ban_user
)
from keyboards import (
    kb_main, kb_back, kb_settings, kb_lang, kb_vip,
    kb_ai_personalities, kb_admin
)
from text_utils import bold, script
import time

START_TIME = time.time()


def uptime_str():
    elapsed = int(time.time() - START_TIME)
    h, rem = divmod(elapsed, 3600)
    m, s = divmod(rem, 60)
    return f"{h}h {m}m {s}s"


async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    u = update.effective_user
    ensure_user(u.id, u.username or "", u.first_name or "")

    # referral deep-link: /start ref_CODE
    if context.args and context.args[0].startswith("ref_"):
        from database import get_by_referral_code, bind_referral
        code = context.args[0][4:]
        referrer = get_by_referral_code(code)
        if referrer and referrer["uid"] != u.id:
            bind_referral(u.id, referrer["uid"])

    if is_vip(u.id):
        badge = "👑 VIP"
    else:
        badge = "🆓 Free"

    txt = (
        f"╭━━━〔 {bold('RK RAJA XWD')} 〕━━━╮\n"
        f"┃  🔥 {bold('ULTIMATE AI EXPERIENCE')}\n"
        f"╰━━━━━━━━━━━━━━━━━━╯\n\n"
        f"👋 Welcome, {bold(u.first_name or 'Friend')}!\n"
        f"🆔 {u.id}\n"
        f"🎫 Status: {badge}\n"
        f"🤖 AI Left Today: {ai_remaining(u.id)}\n"
        f"👥 Total Users: {count_users()}\n"
        f"⏱️ Uptime: {uptime_str()}\n"
        f"🟢 Online: YES\n\n"
        f"👇 Menu se koi feature choose karo:"
    )
    await update.message.reply_text(txt, reply_markup=kb_main())


async def cmd_help(update: Update, context: ContextTypes.DEFAULT_TYPE):
    txt = (
        f"📖 {bold('HELP CENTER')}\n\n"
        f"🔹 /start — Main menu\n"
        f"🔹 /menu — Open menu\n"
        f"🔹 /ai — AI chat\n"
        f"🔹 /shayari — Shayari studio\n"
        f"🔹 /song — Music center\n"
        f"🔹 /media — Media center\n"
        f"🔹 /instagram — Instagram tools\n"
        f"🔹 /caption — Caption generator\n"
        f"🔹 /bio — Bio generator\n"
        f"🔹 /voice — Voice AI\n"
        f"🔹 /fun — Entertainment\n"
        f"🔹 /vip — VIP info\n"
        f"🔹 /profile — Your profile\n"
        f"🔹 /settings — Bot settings\n"
        f"🔹 /feedback — Send feedback\n\n"
        f"💡 Tip: AI chat ke liye koi bhi normal message bhejo."
    )
    await update.message.reply_text(txt, reply_markup=kb_back())


async def cmd_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        f"🏠 {bold('Main Menu')}\n\nChoose a feature:",
        reply_markup=kb_main(),
    )


async def cmd_profile(update: Update, context: ContextTypes.DEFAULT_TYPE):
    u = update.effective_user
    ensure_user(u.id, u.username or "", u.first_name or "")
    user = get_user(u.id)

    vip_status = "👑 VIP" if is_vip(u.id) else "🆓 Free"
    if user["vip_expiry"]:
        vip_expiry = user["vip_expiry"][:10]
    else:
        vip_expiry = "—"

    txt = (
        f"👤 {bold('PROFILE')}\n\n"
        f"🆔 UID: {user['uid']}\n"
        f"📛 Name: {user['first_name']}\n"
        f"🔤 Username: @{user['username'] or '—'}\n"
        f"🎫 Status: {vip_status}\n"
        f"📅 VIP Expiry: {vip_expiry}\n"
        f"⭐ Points: {user['points']}\n"
        f"🔗 Referral Code: {user['referral_code']}\n"
        f"👥 Referrals: {referral_count(u.id)}\n"
        f"💬 AI Used Today: {user['ai_used_today']}\n"
        f"🌐 Language: {user['language']}\n"
        f"🎭 AI Personality: {user['ai_personality']}\n"
    )
    await update.message.reply_text(txt, reply_markup=kb_back())


async def cmd_settings(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        f"⚙️ {bold('SETTINGS')}\n\nKya change karna hai?",
        reply_markup=kb_settings(),
    )


async def cmd_feedback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📝 Apna feedback ya message likho — main admin tak pahucha dunga."
    )
    context.user_data["awaiting_feedback"] = True


async def cmd_vip(update: Update, context: ContextTypes.DEFAULT_TYPE):
    u = update.effective_user
    ensure_user(u.id, u.username or "", u.first_name or "")
    status = "👑 VIP Active" if is_vip(u.id) else "🆓 Free User"

    txt = (
        f"👑 {bold('VIP MEMBERSHIP')}\n\n"
        f"Status: {status}\n\n"
        f"✨ {bold('VIP Benefits')}\n"
        f"• {config.VIP_DAILY_AI} AI messages/day\n"
        f"• Priority support\n"
        f"• Unlimited shayari\n"
        f"• Premium features\n\n"
        f"🎟️ Code redeem karo ya admin se contact karo."
    )
    await update.message.reply_text(txt, reply_markup=kb_vip())


async def cmd_admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    u = update.effective_user
    if not config.is_admin(u.id):
        await update.message.reply_text(
            "🚫 Access Denied.\nYeh command sirf admin ke liye hai."
        )
        return
    txt = (
        f"👑 {bold('ADMIN PANEL')}\n\n"
        f"Admin UID: {u.id}\n"
        f"Total Users: {count_users()}\n"
        f"Total VIPs: {count_vip()}\n\n"
        f"Choose an option:"
    )
    await update.message.reply_text(txt, reply_markup=kb_admin())


async def cmd_referral(update: Update, context: ContextTypes.DEFAULT_TYPE):
    u = update.effective_user
    ensure_user(u.id, u.username or "", u.first_name or "")
    user = get_user(u.id)
    bot = context.bot
    link = f"https://t.me/{config.BOT_USERNAME}?start=ref_{user['referral_code']}"

    txt = (
        f"🔗 {bold('REFERRAL SYSTEM')}\n\n"
        f"Your code: {bold(user['referral_code'])}\n"
        f"Your link: {link}\n\n"
        f"👥 Total Referrals: {referral_count(u.id)}\n"
        f"⭐ Points: {user['points']}\n\n"
        f"💡 Har referral par +10 points milte hain!"
    )
    await update.message.reply_text(txt, reply_markup=kb_back())

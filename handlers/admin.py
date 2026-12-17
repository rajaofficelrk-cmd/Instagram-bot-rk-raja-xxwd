from telegram import Update
from telegram.ext import ContextTypes
from config import config
from database import (
    count_users, count_vip, count_banned, count_new_today, count_active_today,
    ban_user, set_vip, remove_vip, get_user, get_all_users, get_admin_logs,
    set_setting, is_maintenance, add_admin_log, create_vip_code
)
from keyboards import kb_admin, kb_back
from text_utils import bold


def _admin_guard(uid: int) -> bool:
    return config.is_admin(uid)


async def cmd_stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    u = update.effective_user
    if not _admin_guard(u.id):
        await update.message.reply_text("🚫 Access Denied — sirf admin.")
        return

    txt = (
        f"📊 {bold('BOT STATS')}\n\n"
        f"👥 Total Users: {count_users()}\n"
        f"🆕 New Today: {count_new_today()}\n"
        f"🟢 Active Today: {count_active_today()}\n"
        f"👑 VIPs: {count_vip()}\n"
        f"🚫 Banned: {count_banned()}\n"
        f"🔧 Maintenance: {'ON' if is_maintenance() else 'OFF'}\n"
    )
    await update.message.reply_text(txt)


async def cmd_broadcast(update: Update, context: ContextTypes.DEFAULT_TYPE):
    u = update.effective_user
    if not _admin_guard(u.id):
        await update.message.reply_text("🚫 Access Denied.")
        return
    context.user_data["flow"] = "admin_broadcast"
    await update.message.reply_text("📢 Broadcast message likho (sabhi users ko jayega):")


async def cmd_ban(update: Update, context: ContextTypes.DEFAULT_TYPE):
    u = update.effective_user
    if not _admin_guard(u.id):
        await update.message.reply_text("🚫 Access Denied.")
        return
    if not context.args:
        await update.message.reply_text("Usage: /ban <uid>")
        return
    try:
        target = int(context.args[0])
    except ValueError:
        await update.message.reply_text("❌ Invalid UID.")
        return
    ban_user(target, True)
    add_admin_log(u.id, "ban", str(target))
    await update.message.reply_text(f"🚫 Banned {target}")


async def cmd_unban(update: Update, context: ContextTypes.DEFAULT_TYPE):
    u = update.effective_user
    if not _admin_guard(u.id):
        await update.message.reply_text("🚫 Access Denied.")
        return
    if not context.args:
        await update.message.reply_text("Usage: /unban <uid>")
        return
    try:
        target = int(context.args[0])
    except ValueError:
        await update.message.reply_text("❌ Invalid UID.")
        return
    ban_user(target, False)
    add_admin_log(u.id, "unban", str(target))
    await update.message.reply_text(f"✅ Unbanned {target}")


async def cmd_userinfo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    u = update.effective_user
    if not _admin_guard(u.id):
        await update.message.reply_text("🚫 Access Denied.")
        return
    if not context.args:
        await update.message.reply_text("Usage: /userinfo <uid>")
        return
    try:
        target = int(context.args[0])
    except ValueError:
        await update.message.reply_text("❌ Invalid UID.")
        return
    usr = get_user(target)
    if not usr:
        await update.message.reply_text("❌ User not found.")
        return
    txt = (
        f"👤 {bold('USER INFO')}\n\n"
        f"🆔 {usr['uid']}\n"
        f"📛 {usr['first_name']}\n"
        f"🔤 @{usr['username'] or '—'}\n"
        f"👑 VIP: {'Yes' if usr['is_vip'] else 'No'}\n"
        f"🚫 Banned: {'Yes' if usr['is_banned'] else 'No'}\n"
        f"⭐ Points: {usr['points']}\n"
        f"💬 AI Used Today: {usr['ai_used_today']}\n"
        f"📅 Joined: {usr['joined_at'][:10]}\n"
    )
    await update.message.reply_text(txt)


async def cmd_addvip(update: Update, context: ContextTypes.DEFAULT_TYPE):
    u = update.effective_user
    if not _admin_guard(u.id):
        await update.message.reply_text("🚫 Access Denied.")
        return
    if len(context.args) < 2:
        await update.message.reply_text("Usage: /addvip <uid> <days>")
        return
    try:
        target = int(context.args[0])
        days = int(context.args[1])
    except ValueError:
        await update.message.reply_text("❌ Invalid args.")
        return
    set_vip(target, days)
    add_admin_log(u.id, "addvip", f"{target}:{days}d")
    await update.message.reply_text(f"👑 VIP added to {target} for {days} days.")


async def cmd_removevip(update: Update, context: ContextTypes.DEFAULT_TYPE):
    u = update.effective_user
    if not _admin_guard(u.id):
        await update.message.reply_text("🚫 Access Denied.")
        return
    if not context.args:
        await update.message.reply_text("Usage: /removevip <uid>")
        return
    try:
        target = int(context.args[0])
    except ValueError:
        await update.message.reply_text("❌ Invalid UID.")
        return
    remove_vip(target)
    add_admin_log(u.id, "removevip", str(target))
    await update.message.reply_text(f"✅ VIP removed from {target}")


async def cmd_users(update: Update, context: ContextTypes.DEFAULT_TYPE):
    u = update.effective_user
    if not _admin_guard(u.id):
        await update.message.reply_text("🚫 Access Denied.")
        return
    users = get_all_users(limit=20)
    lines = [f"👥 {bold('USERS (last 20)')}\n"]
    for usr in users:
        badge = "👑" if usr["is_vip"] else ""
        ban = "🚫" if usr["is_banned"] else ""
        lines.append(
            f"{badge}{ban} {usr['uid']} — {usr['first_name'][:20]} — @{usr['username'] or '—'}"
        )
    await update.message.reply_text("\n".join(lines))


async def cmd_maintenance(update: Update, context: ContextTypes.DEFAULT_TYPE):
    u = update.effective_user
    if not _admin_guard(u.id):
        await update.message.reply_text("🚫 Access Denied.")
        return
    current = is_maintenance()
    new = "0" if current else "1"
    set_setting("maintenance", new)
    add_admin_log(u.id, "maintenance", new)
    await update.message.reply_text(f"🔧 Maintenance: {'ON' if new == '1' else 'OFF'}")


async def cmd_logs(update: Update, context: ContextTypes.DEFAULT_TYPE):
    u = update.effective_user
    if not _admin_guard(u.id):
        await update.message.reply_text("🚫 Access Denied.")
        return
    logs = get_admin_logs(limit=20)
    if not logs:
        await update.message.reply_text("No logs yet.")
        return
    lines = [f"📜 {bold('ADMIN LOGS')}\n"]
    for log in logs:
        lines.append(f"• {log['created_at'][:19]} | {log['admin_uid']} | {log['action']} | {log['target']}")
    await update.message.reply_text("\n".join(lines))


async def handle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    u = update.effective_user
    if not _admin_guard(u.id):
        await q.message.reply_text("🚫 Access Denied.")
        return

    data = q.data
    if data == "admin:stats":
        txt = (
            f"📊 {bold('BOT STATS')}\n\n"
            f"👥 Users: {count_users()}\n"
            f"🆕 New Today: {count_new_today()}\n"
            f"👑 VIPs: {count_vip()}\n"
            f"🚫 Banned: {count_banned()}\n"
            f"🔧 Maintenance: {'ON' if is_maintenance() else 'OFF'}"
        )
        await q.message.reply_text(txt, reply_markup=kb_back("menu:admin"))
    elif data == "admin:broadcast":
        context.user_data["flow"] = "admin_broadcast"
        await q.message.reply_text("📢 Message likho:")
    elif data == "admin:maint":
        current = is_maintenance()
        new = "0" if current else "1"
        set_setting("maintenance", new)
        add_admin_log(u.id, "maintenance", new)
        await q.message.reply_text(f"🔧 Maintenance: {'ON' if new == '1' else 'OFF'}")
    elif data == "admin:logs":
        logs = get_admin_logs(limit=15)
        if not logs:
            await q.message.reply_text("No logs.")
        else:
            lines = ["📜 Recent logs:"]
            for log in logs:
                lines.append(f"• {log['action']} | {log['target']}")
            await q.message.reply_text("\n".join(lines))
    elif data == "admin:users":
        users = get_all_users(limit=20)
        lines = ["👥 Last 20 users:"]
        for usr in users:
            badge = "👑" if usr["is_vip"] else ""
            lines.append(f"{badge} {usr['uid']} — {usr['first_name'][:20]}")
        await q.message.reply_text("\n".join(lines))
    elif data == "admin:banned":
        users = [u for u in get_all_users() if u["is_banned"]]
        if not users:
            await q.message.reply_text("No banned users.")
        else:
            lines = ["🚫 Banned users:"]
            for usr in users[:20]:
                lines.append(f"• {usr['uid']} — {usr['first_name']}")
            await q.message.reply_text("\n".join(lines))
    elif data == "admin:vips":
        users = [u for u in get_all_users() if u["is_vip"]]
        if not users:
            await q.message.reply_text("No VIP users.")
        else:
            lines = ["👑 VIP users:"]
            for usr in users[:20]:
                lines.append(f"• {usr['uid']} — {usr['first_name']} (exp {usr['vip_expiry'][:10] if usr['vip_expiry'] else '—'})")
            await q.message.reply_text("\n".join(lines))

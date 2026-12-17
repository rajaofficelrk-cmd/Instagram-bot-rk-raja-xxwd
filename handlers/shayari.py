import random
from telegram import Update
from telegram.ext import ContextTypes
from keyboards import kb_shayari_categories, kb_shayari_after, kb_back
from shayari_data import get_shayari
from text_utils import bold, script


async def cmd_shayari(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        f"📝 {bold('SHAYARI STUDIO')}\n\nCategory choose karo:",
        reply_markup=kb_shayari_categories(),
    )


async def handle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    data = q.data

    if data.startswith("shayari:cat:"):
        cat = data.split(":")[-1]
        await _send_shayari(q, cat)
    elif data.startswith("shayari:regen:"):
        cat = data.split(":")[-1]
        await _send_shayari(q, cat)
    elif data.startswith("shayari:bold:"):
        cat = data.split(":")[-1]
        await _send_shayari(q, cat, fancy=True)


async def _send_shayari(q, cat: str, fancy: bool = False):
    sh = get_shayari(cat)
    text = random.choice(sh)
    if fancy:
        text = script(text)
    caption = f"📝 {bold('Shayari')}\n\n{text}"
    try:
        await q.edit_message_text(
            caption,
            reply_markup=kb_shayari_after(cat),
        )
    except Exception:
        await q.message.reply_text(caption, reply_markup=kb_shayari_after(cat))

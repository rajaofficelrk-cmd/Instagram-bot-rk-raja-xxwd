import random
from telegram import Update
from telegram.ext import ContextTypes
from keyboards import kb_fun, kb_back
from text_utils import bold

JOKES = [
    "Teacher: Beta, tumhari shaadi kab hogi?\nStudent: Sir, pehle padhai 😂",
    "Wife: Tum mujhe kitna pyaar karte ho?\nHusband: Utna hi jitna phone ka battery percentage 😅",
    "Doctor: Aapko kya taklif hai?\nPatient: Doctor sahab, WhatsApp status pe 'active' nahi dikh raha 😂",
    "Mummy: Padh le beta!\nBeta: Mummy aap padh lo, mera syllabus same hai 😂",
    "Aadmi: Boss, salary badha do!\nBoss: Tumhari performance badhao!\nAadmi: Kaam toh aap karte nahi ho... 😂",
]

RIDDLES = [
    "Jitna bada hota hai, utna hi chhota dikhta hai. Kya hai? → Andhera",
    "Jiski koi aankh nahi hoti, par dekhta hai sab kuch. Kya hai? → Sapna",
    "Paani mein rehta hai, par paani nahi peeta. Kya hai? → Machhli",
    "Doodh deta hai, ghaas khaata hai. Kya hai? → Gaay",
    "Sabki hoti hai, par kisi ko dikhti nahi. Kya hai? → Umar",
]

QUOTES = [
    "Success is not final, failure is not fatal — courage to continue matters. 💪",
    "Khud pe vishwas rakho, duniya khud rasta degi. ✨",
    "Haar kar baithna mat, baar-baar uthna hi zindagi hai. 🔥",
    "Dream big, work hard, stay humble. 💫",
]

FACTS = [
    "Octopuses have three hearts. 🐙",
    "Honey never spoils — it can last thousands of years. 🍯",
    "Your brain uses 20% of your body's total energy. 🧠",
    "Bananas are berries, but strawberries are not. 🍌",
]

TRUTH_DARE_SAFE = [
    ("Truth", "Tumhari zindagi ka sabse embarrassing moment kya tha?"),
    ("Truth", "Aakhri baar kisi se jhooth kab bola tha?"),
    ("Truth", "Tumhari pehli crush kaun thi?"),
    ("Dare", "Apni profile pic change karo 24 ghante ke liye!"),
    ("Dare", "Apne 3 doston ko 'I love you' bhejo!"),
    ("Dare", "Apni aakhri 5 chats ka screenshot bhejo!"),
]

CHALLENGES = [
    "📸 Aaj ek selfie click karo bina filter ke!",
    "🎵 Aaj ek naya song suno jo pehle nahi suna!",
    "💬 Kisi purane dost ko aaj message karo!",
    "✍️ Aaj 3 line ki shayari likho!",
]


async def cmd_fun(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        f"🎭 {bold('FUN & ENTERTAINMENT')}\n\nKya karna hai?",
        reply_markup=kb_fun(),
    )


async def handle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    cmd = q.data.split(":")[-1]

    if cmd == "joke":
        await q.message.reply_text(f"😂 {bold('Joke')}\n\n{random.choice(JOKES)}", reply_markup=kb_back("menu:fun"))
    elif cmd == "riddle":
        await q.message.reply_text(f"🧩 {bold('Riddle')}\n\n{random.choice(RIDDLES)}", reply_markup=kb_back("menu:fun"))
    elif cmd == "quote":
        await q.message.reply_text(f"💭 {bold('Quote')}\n\n{random.choice(QUOTES)}", reply_markup=kb_back("menu:fun"))
    elif cmd == "fact":
        await q.message.reply_text(f"💡 {bold('Fact')}\n\n{random.choice(FACTS)}", reply_markup=kb_back("menu:fun"))
    elif cmd == "truth_dare":
        kind, text = random.choice(TRUTH_DARE_SAFE)
        await q.message.reply_text(f"🔥 {bold(kind)}\n\n{text}", reply_markup=kb_back("menu:fun"))
    elif cmd == "challenge":
        await q.message.reply_text(f"📅 {bold('Daily Challenge')}\n\n{random.choice(CHALLENGES)}", reply_markup=kb_back("menu:fun"))
    elif cmd == "quiz":
        await q.message.reply_text(
            "🎯 Quiz:\n\n"
            "Q: Bharat ka pehla Prime Minister kaun tha?\n"
            "A) Jawaharlal Nehru\nB) Mahatma Gandhi\nC) Sardar Patel\nD) Indira Gandhi\n\n"
            "Jawab bhejo (A/B/C/D):"
        )
    elif cmd == "emoji":
        await q.message.reply_text("🌈 Emoji game: Bhejo koi 3 emoji, main story banata hoon!", reply_markup=kb_back("menu:fun"))

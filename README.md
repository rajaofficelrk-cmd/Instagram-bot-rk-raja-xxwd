# 👑 RK RAJA XWD — Ultimate AI Telegram Bot

Premium black+red themed all-in-one Telegram bot with AI chat, shayari, music, media, voice, fun, VIP, referral, and admin panel.

## ✨ Features

- 🤖 Human-like AI chat (Groq/Gemini/OpenAI) with 8 personalities
- 📝 Shayari studio — 14 categories, fancy fonts
- 🎵 Music search via iTunes (previews + official links)
- 🎨 AI image generation (Pollinations, free)
- 📸 Instagram link preview
- ✨ Content studio — YT/IG/FB/TG captions, hashtags, bios
- 🎙️ Voice AI — STT (Groq Whisper) + TTS (gTTS)
- 🎭 Fun — jokes, riddles, quotes, facts, truth/dare
- 👑 VIP membership with redeem codes
- 🔗 Referral system with points + leaderboard
- 👑 Admin panel — UID-restricted (only ADMIN_UID + ADMIN_UIDS)

## 🚀 Deploy on Render

1. **Telegram bot banao** — [@BotFather](https://t.me/BotFather) → `/newbot` → token lo
2. **Apna UID nikalo** — [@userinfobot](https://t.me/userinfobot) → `/start`
3. **Groq API key lo** (free) — https://console.groq.com/keys
4. **GitHub repo banao** — yeh saari files push karo
5. **Render → New → Worker** → repo select → env vars set karo:
   - `BOT_TOKEN` = your bot token
   - `ADMIN_UID` = your Telegram UID
   - `BOT_USERNAME` = your bot username (without @)
   - `GROQ_API_KEY` = your Groq key
6. **Deploy** → 2-3 minute → bot live

## 🖥️ Local Run

```bash
pip install -r requirements.txt
cp .env.example .env
# edit .env with your keys
python bot.py

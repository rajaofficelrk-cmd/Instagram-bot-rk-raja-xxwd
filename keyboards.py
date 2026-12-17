from telegram import InlineKeyboardButton, InlineKeyboardMarkup


def kb_main():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🤖 AI Chat", callback_data="menu:ai"),
         InlineKeyboardButton("📝 Shayari", callback_data="menu:shayari")],
        [InlineKeyboardButton("🎵 Music", callback_data="menu:music"),
         InlineKeyboardButton("🎬 Media", callback_data="menu:media")],
        [InlineKeyboardButton("📸 Instagram", callback_data="menu:instagram"),
         InlineKeyboardButton("✨ Content", callback_data="menu:content")],
        [InlineKeyboardButton("🎙️ Voice AI", callback_data="menu:voice"),
         InlineKeyboardButton("🎭 Fun", callback_data="menu:fun")],
        [InlineKeyboardButton("👑 VIP", callback_data="menu:vip"),
         InlineKeyboardButton("🔗 Referral", callback_data="menu:referral")],
        [InlineKeyboardButton("⚙️ Settings", callback_data="menu:settings"),
         InlineKeyboardButton("📖 Help", callback_data="menu:help")],
        [InlineKeyboardButton("👤 Profile", callback_data="menu:profile")],
    ])


def kb_back(target="menu:home"):
    return InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Back", callback_data=target)]])


def kb_shayari_categories():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("❤️ Love", callback_data="shayari:cat:love"),
         InlineKeyboardButton("💔 Sad", callback_data="shayari:cat:sad")],
        [InlineKeyboardButton("😎 Attitude", callback_data="shayari:cat:attitude"),
         InlineKeyboardButton("🤝 Friendship", callback_data="shayari:cat:friendship")],
        [InlineKeyboardButton("🎂 Birthday", callback_data="shayari:cat:birthday"),
         InlineKeyboardButton("😂 Funny", callback_data="shayari:cat:funny")],
        [InlineKeyboardButton("🔥 Motivational", callback_data="shayari:cat:motivational"),
         InlineKeyboardButton("👑 Royal", callback_data="shayari:cat:royal")],
        [InlineKeyboardButton("🥺 Bewafa", callback_data="shayari:cat:bewafa"),
         InlineKeyboardButton("📝 Bio", callback_data="shayari:cat:bio")],
        [InlineKeyboardButton("💬 Captions", callback_data="shayari:cat:captions"),
         InlineKeyboardButton("🇮🇳 Hindi Status", callback_data="shayari:cat:hindi_status")],
        [InlineKeyboardButton("🇬🇧 English Status", callback_data="shayari:cat:english_status"),
         InlineKeyboardButton("🌐 Hinglish Status", callback_data="shayari:cat:hinglish_status")],
        [InlineKeyboardButton("🔙 Back", callback_data="menu:home")],
    ])


def kb_shayari_after(cat: str):
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🔄 Regenerate", callback_data=f"shayari:regen:{cat}"),
         InlineKeyboardButton("✨ Bold", callback_data=f"shayari:bold:{cat}")],
        [InlineKeyboardButton("🔙 Categories", callback_data="menu:shayari"),
         InlineKeyboardButton("🏠 Home", callback_data="menu:home")],
    ])


def kb_ai_personalities():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("😊 Friendly", callback_data="ai:p:friendly"),
         InlineKeyboardButton("😎 Attitude", callback_data="ai:p:attitude")],
        [InlineKeyboardButton("😂 Funny", callback_data="ai:p:funny"),
         InlineKeyboardButton("💕 Romantic", callback_data="ai:p:romantic")],
        [InlineKeyboardButton("🔥 Motivational", callback_data="ai:p:motivational"),
         InlineKeyboardButton("🧠 Teacher", callback_data="ai:p:teacher")],
        [InlineKeyboardButton("🎮 Gamer", callback_data="ai:p:gamer"),
         InlineKeyboardButton("🤐 Mysterious", callback_data="ai:p:mysterious")],
        [InlineKeyboardButton("🔄 Reset Chat", callback_data="ai:reset"),
         InlineKeyboardButton("🏠 Home", callback_data="menu:home")],
    ])


def kb_fun():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("😂 Joke", callback_data="fun:joke"),
         InlineKeyboardButton("🧩 Riddle", callback_data="fun:riddle")],
        [InlineKeyboardButton("🎯 Quiz", callback_data="fun:quiz"),
         InlineKeyboardButton("🔥 Truth/Dare", callback_data="fun:truth_dare")],
        [InlineKeyboardButton("💭 Quote", callback_data="fun:quote"),
         InlineKeyboardButton("💡 Fact", callback_data="fun:fact")],
        [InlineKeyboardButton("🌈 Emoji Game", callback_data="fun:emoji"),
         InlineKeyboardButton("📅 Daily Challenge", callback_data="fun:challenge")],
        [InlineKeyboardButton("🔙 Back", callback_data="menu:home")],
    ])


def kb_settings():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🌐 Language", callback_data="set:lang"),
         InlineKeyboardButton("🎭 AI Personality", callback_data="set:ai_p")],
        [InlineKeyboardButton("🧹 Clear Chat", callback_data="set:clear_chat"),
         InlineKeyboardButton("🗑️ Delete Data", callback_data="set:delete_data")],
        [InlineKeyboardButton("📊 Usage", callback_data="set:usage"),
         InlineKeyboardButton("🔙 Back", callback_data="menu:home")],
    ])


def kb_lang():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🇮🇳 Hindi", callback_data="set:lang:hi"),
         InlineKeyboardButton("🇬🇧 English", callback_data="set:lang:en")],
        [InlineKeyboardButton("🌐 Hinglish", callback_data="set:lang:hinglish")],
        [InlineKeyboardButton("🔙 Back", callback_data="menu:settings")],
    ])


def kb_vip():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🎟️ Redeem Code", callback_data="vip:redeem")],
        [InlineKeyboardButton("📊 My Status", callback_data="vip:status")],
        [InlineKeyboardButton("🔙 Back", callback_data="menu:home")],
    ])


def kb_content():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📺 YouTube Desc", callback_data="content:yt"),
         InlineKeyboardButton("📸 IG Caption", callback_data="content:ig")],
        [InlineKeyboardButton("📘 FB Post", callback_data="content:fb"),
         InlineKeyboardButton("📢 TG Post", callback_data="content:tg")],
        [InlineKeyboardButton("🎮 Gaming Desc", callback_data="content:game"),
         InlineKeyboardButton("🎬 Reels Ideas", callback_data="content:reels")],
        [InlineKeyboardButton("🔥 Viral Titles", callback_data="content:viral"),
         InlineKeyboardButton("🏷️ Hashtags", callback_data="content:hashtags")],
        [InlineKeyboardButton("👤 Bio", callback_data="content:bio"),
         InlineKeyboardButton("💼 Business", callback_data="content:biz")],
        [InlineKeyboardButton("🔙 Back", callback_data="menu:home")],
    ])


def kb_instagram():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🔗 Link Preview", callback_data="ig:preview"),
         InlineKeyboardButton("🖼️ IG Image", callback_data="ig:image")],
        [InlineKeyboardButton("💬 Caption", callback_data="content:ig"),
         InlineKeyboardButton("🏷️ Hashtags", callback_data="content:hashtags")],
        [InlineKeyboardButton("👤 Bio", callback_data="content:bio"),
         InlineKeyboardButton("💡 Content Ideas", callback_data="ig:ideas")],
        [InlineKeyboardButton("🔙 Back", callback_data="menu:home")],
    ])


def kb_media():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🖼️ AI Image", callback_data="media:image"),
         InlineKeyboardButton("🎭 Sticker Info", callback_data="media:sticker")],
        [InlineKeyboardButton("📄 Send File", callback_data="media:file"),
         InlineKeyboardButton("🎙️ Voice", callback_data="media:voice")],
        [InlineKeyboardButton("🔙 Back", callback_data="menu:home")],
    ])


def kb_music():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🎵 Search Song", callback_data="music:search")],
        [InlineKeyboardButton("🔥 Trending", callback_data="music:trending"),
         InlineKeyboardButton("🎭 By Mood", callback_data="music:mood")],
        [InlineKeyboardButton("🔙 Back", callback_data="menu:home")],
    ])


def kb_voice():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🗣️ Text → Voice", callback_data="voice:tts")],
        [InlineKeyboardButton("🎤 Voice → Text", callback_data="voice:stt")],
        [InlineKeyboardButton("🔙 Back", callback_data="menu:home")],
    ])


def kb_admin():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📊 Stats", callback_data="admin:stats"),
         InlineKeyboardButton("👥 Users", callback_data="admin:users")],
        [InlineKeyboardButton("🚫 Banned", callback_data="admin:banned"),
         InlineKeyboardButton("👑 VIPs", callback_data="admin:vips")],
        [InlineKeyboardButton("📢 Broadcast", callback_data="admin:broadcast")],
        [InlineKeyboardButton("🔧 Maintenance", callback_data="admin:maint")],
        [InlineKeyboardButton("📜 Admin Logs", callback_data="admin:logs")],
        [InlineKeyboardButton("🔙 Back", callback_data="menu:home")],
    ])

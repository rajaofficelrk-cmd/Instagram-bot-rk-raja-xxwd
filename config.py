import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    # ----- Telegram -----
    BOT_TOKEN = os.getenv("BOT_TOKEN", "")
    BOT_USERNAME = os.getenv("BOT_USERNAME", "rk_raja_xwd_bot")
    BOT_NAME = "RK RAJA XWD"

    # ----- Admin (only these UIDs can use admin commands) -----
    ADMIN_UID = int(os.getenv("ADMIN_UID", "0") or 0)
    ADMIN_UIDS = [
        int(x) for x in os.getenv("ADMIN_UIDS", "").split(",") if x.strip()
    ]

    # ----- AI -----
    AI_PROVIDER = os.getenv("AI_PROVIDER", "groq")  # groq | gemini | openai
    GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
    AI_MODEL = os.getenv("AI_MODEL", "llama-3.3-70b-versatile")

    # ----- DB -----
    DB_PATH = os.getenv("DB_PATH", "rk_raja_xwd.db")

    # ----- Limits -----
    FREE_DAILY_AI = int(os.getenv("FREE_DAILY_AI", "25"))
    VIP_DAILY_AI = int(os.getenv("VIP_DAILY_AI", "500"))

    # ----- VIP -----
    VIP_PRICE_STARS = int(os.getenv("VIP_PRICE_STARS", "0"))

    def is_admin(self, uid: int) -> bool:
        if self.ADMIN_UID and uid == self.ADMIN_UID:
            return True
        return uid in self.ADMIN_UIDS

    def admin_ids(self):
        ids = list(self.ADMIN_UIDS)
        if self.ADMIN_UID:
            ids.append(self.ADMIN_UID)
        return ids


config = Config()

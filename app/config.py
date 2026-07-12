import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    IMAP_HOST = os.getenv("IMAP_HOST")
    IMAP_USER = os.getenv("IMAP_USER")
    IMAP_PASSWORD = os.getenv("IMAP_PASSWORD")
    SMTP_HOST = os.getenv("SMTP_HOST")
    SMTP_PORT = int(os.getenv("SMTP_PORT", 587))
    ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
    AUTO_SEND = os.getenv("AUTO_SEND", "false").lower() == "true"
    POLL_INTERVAL_SECONDS = int(os.getenv("POLL_INTERVAL_SECONDS", 60))
    REPLY_SIGNATURE = os.getenv("REPLY_SIGNATURE", "")

settings = Settings()

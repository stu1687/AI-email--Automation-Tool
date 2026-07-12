import time
import os
from .config import settings
from .email_client import EmailClient
from .ai_responder import AIResponder
from .exceptions import EmailAutomationError
from .logging_config import configure_logging, get_logger

configure_logging(level="INFO")
log = get_logger(__name__)

DRAFTS_DIR = "drafts"


def save_draft(email, reply_body):
    os.makedirs(DRAFTS_DIR, exist_ok=True)
    path = os.path.join(DRAFTS_DIR, f"{email.uid}.txt")
    with open(path, "w") as f:
        f.write(f"To: {email.sender}\nSubject: Re: {email.subject}\n\n{reply_body}")
    log.info("draft_saved", path=path)


def run_once(client: EmailClient, responder: AIResponder):
    emails = client.fetch_unread()
    for email in emails:
        log.info("processing_email", sender=email.sender, subject=email.subject)
        try:
            reply = responder.draft_reply(email.sender, email.subject, email.body)
        except EmailAutomationError as e:
            log.error("reply_generation_failed", sender=email.sender, error=str(e))
            continue

        if settings.AUTO_SEND:
            try:
                client.send_reply(email.sender, email.subject, reply, email.message_id)
            except EmailAutomationError as e:
                log.error("send_failed", sender=email.sender, error=str(e))
        else:
            save_draft(email, reply)


def main():
    client = EmailClient()
    responder = AIResponder()
    log.info("service_started", auto_send=settings.AUTO_SEND)
    while True:
        try:
            run_once(client, responder)
        except EmailAutomationError as e:
            log.error("run_cycle_failed", error=str(e))
        except Exception as e:  # noqa: BLE001 — top-level safety net so the loop never dies
            log.critical("unexpected_error", error=str(e))
        time.sleep(settings.POLL_INTERVAL_SECONDS)


if __name__ == "__main__":
    main()

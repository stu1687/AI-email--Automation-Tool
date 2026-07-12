import smtplib
from email.mime.text import MIMEText
from imapclient import IMAPClient
import pyzmail
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
from .config import settings
from .models import IncomingEmail
from .exceptions import MailboxConnectionError
from .logging_config import get_logger

log = get_logger(__name__)


class EmailClient:
    def __init__(self):
        self.imap_host = settings.IMAP_HOST
        self.user = settings.IMAP_USER
        self.password = settings.IMAP_PASSWORD
        self.smtp_host = settings.SMTP_HOST
        self.smtp_port = settings.SMTP_PORT

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type((OSError, ConnectionError)),
        reraise=True,
    )
    def fetch_unread(self) -> list[IncomingEmail]:
        emails = []
        try:
            with IMAPClient(self.imap_host) as client:
                client.login(self.user, self.password)
                client.select_folder("INBOX")
                uids = client.search(["UNSEEN"])
                if not uids:
                    return []
                response = client.fetch(uids, ["RFC822"])
                for uid, data in response.items():
                    msg = pyzmail.PyzMessage.factory(data[b"RFC822"])
                    sender = msg.get_address("from")[1] if msg.get_address("from") else "unknown"
                    subject = msg.get_subject() or "(no subject)"
                    body = ""
                    if msg.text_part:
                        body = msg.text_part.get_payload().decode(msg.text_part.charset)
                    elif msg.html_part:
                        body = msg.html_part.get_payload().decode(msg.html_part.charset)
                    message_id = msg.get_decoded_header("Message-Id", "")
                    emails.append(IncomingEmail(uid=uid, sender=sender, subject=subject, body=body, message_id=message_id))
        except Exception as e:
            log.error("imap_fetch_failed", error=str(e))
            raise MailboxConnectionError(f"Failed to fetch unread emails: {e}") from e
        log.info("emails_fetched", count=len(emails))
        return emails

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type((OSError, ConnectionError)),
        reraise=True,
    )
    def send_reply(self, to_addr: str, subject: str, body: str, in_reply_to: str = ""):
        msg = MIMEText(body)
        msg["Subject"] = f"Re: {subject}" if not subject.startswith("Re:") else subject
        msg["From"] = self.user
        msg["To"] = to_addr
        if in_reply_to:
            msg["In-Reply-To"] = in_reply_to
            msg["References"] = in_reply_to

        try:
            with smtplib.SMTP(self.smtp_host, self.smtp_port, timeout=15) as server:
                server.starttls()
                server.login(self.user, self.password)
                server.send_message(msg)
        except Exception as e:
            log.error("smtp_send_failed", to=to_addr, error=str(e))
            raise MailboxConnectionError(f"Failed to send reply to {to_addr}: {e}") from e
        log.info("reply_sent", to=to_addr)

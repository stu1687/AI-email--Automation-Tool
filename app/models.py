from dataclasses import dataclass

@dataclass
class IncomingEmail:
    uid: int
    sender: str
    subject: str
    body: str
    message_id: str

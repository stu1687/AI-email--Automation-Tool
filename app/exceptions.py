class EmailAutomationError(Exception):
    """Base exception for this service."""


class MailboxConnectionError(EmailAutomationError):
    """Raised when IMAP/SMTP connection or auth fails."""


class ReplyGenerationError(EmailAutomationError):
    """Raised when the LLM fails to produce a usable reply."""

from anthropic import Anthropic, APIError
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
from .config import settings
from .exceptions import ReplyGenerationError
from .logging_config import get_logger

log = get_logger(__name__)

SYSTEM_PROMPT = """You are a professional email assistant. Draft a concise, polite,
context-appropriate reply to the email below. Match the sender's tone, answer their
questions directly, and keep it under 150 words unless more detail is clearly needed.
Do not invent facts you don't have. End with a placeholder [SIGNATURE] instead of a sign-off."""


class AIResponder:
    def __init__(self):
        self.client = Anthropic(api_key=settings.ANTHROPIC_API_KEY)

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=8),
        retry=retry_if_exception_type(APIError),
        reraise=True,
    )
    def draft_reply(self, sender: str, subject: str, body: str) -> str:
        user_msg = f"From: {sender}\nSubject: {subject}\n\n{body}"
        try:
            response = self.client.messages.create(
                model="claude-sonnet-4-6",
                max_tokens=400,
                system=SYSTEM_PROMPT,
                messages=[{"role": "user", "content": user_msg}],
            )
        except APIError as e:
            log.error("llm_call_failed", sender=sender, error=str(e))
            raise ReplyGenerationError(f"LLM call failed: {e}") from e

        if not response.content:
            raise ReplyGenerationError("Empty response from LLM")

        draft = response.content[0].text
        log.info("reply_drafted", sender=sender, length=len(draft))
        return draft.replace("[SIGNATURE]", settings.REPLY_SIGNATURE)

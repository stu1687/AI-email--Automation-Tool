from unittest.mock import patch, MagicMock
from app.ai_responder import AIResponder


def test_draft_reply_replaces_signature():
    with patch("app.ai_responder.Anthropic") as MockAnthropic:
        mock_client = MagicMock()
        mock_response = MagicMock()
        mock_response.content = [MagicMock(text="Thanks for reaching out! [SIGNATURE]")]
        mock_client.messages.create.return_value = mock_response
        MockAnthropic.return_value = mock_client

        responder = AIResponder()
        result = responder.draft_reply("a@b.com", "Hello", "Hi there")
        assert "[SIGNATURE]" not in result

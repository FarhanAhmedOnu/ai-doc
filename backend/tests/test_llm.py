from unittest.mock import MagicMock

from app.llm import chat


def test_chat_returns_content():
    mock_client = MagicMock()
    mock_client.chat.completions.create.return_value.choices = [
        MagicMock(message=MagicMock(content="hello"))
    ]
    result = chat([{"role": "user", "content": "hi"}], client=mock_client)
    assert result == "hello"
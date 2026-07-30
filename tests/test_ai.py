import pytest
from unittest.mock import patch, MagicMock
from rnet_oauth.ai import ModelClient

@pytest.fixture
def client():
    return ModelClient(model="test_model")

def test_initialization():
    client = ModelClient("test_model")
    assert client.model == "test_model"
    assert client.ai_provider == "https://ai-provider.rnetai.org"

def test_initialization_missing_args():
    with pytest.raises(ValueError):
        ModelClient("")

@patch("urllib.request.urlopen")
def test_chat(mock_urlopen, client):
    mock_response = MagicMock()
    mock_response.read.return_value = b'{"response": "hello"}'
    mock_response.__enter__.return_value = mock_response
    mock_urlopen.return_value = mock_response
    
    result = client.chat({"prompt": "hi"}, "test_token")
    assert result == {"response": "hello"}

@patch("urllib.request.urlopen")
def test_chat_stream(mock_urlopen, client):
    mock_response = MagicMock()
    mock_response.__iter__.return_value = [b'{"text": "he"}', b'{"text": "llo"}']
    mock_urlopen.return_value = mock_response
    
    generator = client.chat_stream({"prompt": "hi"}, "test_token")
    results = list(generator)
    assert results == ['{"text": "he"}', '{"text": "llo"}']

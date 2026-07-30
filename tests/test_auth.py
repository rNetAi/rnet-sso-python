import pytest
from unittest.mock import patch, MagicMock
from rnet_oauth.auth import RNetOAuthClient

@pytest.fixture
def client():
    return RNetOAuthClient(
        client_id="test_client_id",
        client_secret="test_client_secret",
        redirect_uri="http://localhost/callback"
    )

def test_initialization():
    client = RNetOAuthClient("id", "secret", "uri")
    assert client.client_id == "id"
    assert client.issuer == "https://central-backend.rnetai.org"

def test_initialization_missing_args():
    with pytest.raises(ValueError):
        RNetOAuthClient("", "secret", "uri")

def test_generate_pkce(client):
    pkce = client.generate_pkce()
    assert "verifier" in pkce
    assert "challenge" in pkce

def test_get_authorization_url(client):
    url = client.get_authorization_url(challenge="test_challenge", state="test_state")
    assert "response_type=code" in url
    assert "client_id=test_client_id" in url
    assert "redirect_uri=http%3A%2F%2Flocalhost%2Fcallback" in url
    assert "code_challenge=test_challenge" in url
    assert "state=test_state" in url

@patch("urllib.request.urlopen")
def test_exchange_code_for_token(mock_urlopen, client):
    mock_response = MagicMock()
    mock_response.read.return_value = b'{"access_token": "test_token"}'
    mock_response.__enter__.return_value = mock_response
    mock_urlopen.return_value = mock_response
    
    result = client.exchange_code_for_token("test_code")
    assert result == {"access_token": "test_token"}

@patch("urllib.request.urlopen")
def test_get_user_info(mock_urlopen, client):
    mock_response = MagicMock()
    mock_response.read.return_value = b'{"sub": "123"}'
    mock_response.__enter__.return_value = mock_response
    mock_urlopen.return_value = mock_response
    
    result = client.get_user_info("test_token")
    assert result == {"sub": "123"}

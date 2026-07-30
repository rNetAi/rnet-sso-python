import hashlib
import os
import base64
import json
import urllib.request
import urllib.error
from urllib.parse import urlencode
from typing import Optional, Dict, Any

ISSUER = "https://central-backend.rnetai.org"

class RNetOAuthClient:
    """RNet OAuth client for OAuth2 PKCE authentication and user profile retrieval."""

    __slots__ = ("client_id", "client_secret", "redirect_uri")

    def __init__(
        self,
        client_id: str,
        client_secret: str,
        redirect_uri: str
    ):
        """
        Initializes the RNet OAuth client.
        
        Args:
            client_id (str): The client ID.
            client_secret (str): The client secret.
            redirect_uri (str): The redirect URI.
            
        Raises:
            ValueError: If client_id, client_secret, or redirect_uri is missing.
        """
        if not all([client_id, client_secret, redirect_uri]):
            raise ValueError("client_id, client_secret, and redirect_uri are required")

        self.client_id = client_id
        self.client_secret = client_secret
        self.redirect_uri = redirect_uri

    @property
    def issuer(self) -> str:
        """
        Returns the issuer URL.
        
        Returns:
            str: The issuer URL.
        """
        return ISSUER

    def generate_pkce(self) -> Dict[str, str]:
        """
        Generates a PKCE code_verifier and code_challenge.
        
        Returns:
            Dict[str, str]: A dictionary containing the verifier and challenge.
        """
        verifier_bytes = os.urandom(32)
        verifier = base64.urlsafe_b64encode(verifier_bytes).decode('utf-8').replace('=', '')
        
        challenge_hash = hashlib.sha256(verifier.encode('utf-8')).digest()
        challenge = base64.urlsafe_b64encode(challenge_hash).decode('utf-8').replace('=', '')
        
        return {"verifier": verifier, "challenge": challenge}

    def get_authorization_url(self, challenge: Optional[str] = None, state: Optional[str] = None) -> str:
        """
        Generates the authorization URL.
        
        Args:
            challenge (Optional[str]): The PKCE code challenge.
            state (Optional[str]): An optional state string.
            
        Returns:
            str: The authorization URL.
        """
        params = {
            "response_type": "code",
            "client_id": self.client_id,
            "redirect_uri": self.redirect_uri,
            "scope": "openid profile email"
        }

        if challenge:
            params["code_challenge"] = challenge
            params["code_challenge_method"] = "S256"
            
        if state:
            params["state"] = state

        return f"{ISSUER}/oauth2/authorize?{urlencode(params)}"

    def exchange_code_for_token(self, code: str, code_verifier: Optional[str] = None) -> Dict[str, Any]:
        """
        Exchanges an authorization code for tokens.
        
        Args:
            code (str): The authorization code.
            code_verifier (Optional[str]): The PKCE code verifier.
            
        Returns:
            Dict[str, Any]: The token response.
        """
        payload = {
            "grant_type": "authorization_code",
            "code": code,
            "redirect_uri": self.redirect_uri
        }
        if code_verifier:
            payload["code_verifier"] = code_verifier

        return self._post_token(payload)

    def refresh_access_token(self, refresh_token: str) -> Dict[str, Any]:
        """
        Renews tokens using a refresh token.
        
        Args:
            refresh_token (str): The refresh token.
            
        Returns:
            Dict[str, Any]: The token response.
        """
        payload = {
            "grant_type": "refresh_token",
            "refresh_token": refresh_token
        }
        return self._post_token(payload)

    def get_user_info(self, access_token: str) -> Dict[str, Any]:
        """
        Fetches the authenticated user's profile from the OAuth UserInfo endpoint.
        
        Args:
            access_token (str): The access token.
            
        Returns:
            Dict[str, Any]: The user profile data.
            
        Raises:
            ValueError: If access_token is missing.
        """
        if not access_token:
            raise ValueError("access_token is required")

        req = urllib.request.Request(
            f"{ISSUER}/userinfo",
            headers={
                'Accept': 'application/json',
                'Authorization': f'Bearer {access_token}'
            },
            method='GET'
        )

        try:
            with urllib.request.urlopen(req) as response:
                return json.loads(response.read().decode('utf-8'))
        except urllib.error.HTTPError as e:
            self._handle_error(e)

    def _post_token(self, payload: Dict[str, str]) -> Dict[str, Any]:
        url = f"{ISSUER}/oauth2/token"
        data = urlencode(payload).encode('utf-8')
        
        auth = base64.b64encode(f"{self.client_id}:{self.client_secret}".encode('utf-8')).decode('utf-8')
        
        req = urllib.request.Request(
            url,
            data=data,
            headers={
                'Content-Type': 'application/x-www-form-urlencoded',
                'Authorization': f'Basic {auth}'
            },
            method='POST'
        )

        try:
            with urllib.request.urlopen(req) as response:
                return json.loads(response.read().decode('utf-8'))
        except urllib.error.HTTPError as e:
            self._handle_error(e)

    def _handle_error(self, e: urllib.error.HTTPError):
        try:
            error_data = json.loads(e.read().decode('utf-8'))
            msg = error_data.get("error", str(e))
        except:
            msg = str(e)
        raise RuntimeError(f"Request failed: {e.code} - {msg}")

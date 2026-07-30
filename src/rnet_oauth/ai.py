import json
import urllib.request
import urllib.error
from urllib.parse import urlencode
from typing import Dict, Any, Generator

AI_PROVIDER = "https://ai-provider.rnetai.org"

class ModelClient:
    """AI model client for chat and streaming interactions via RNet AI Provider."""

    __slots__ = ("model",)

    def __init__(self, model: str):
        """
        Initializes the Model Client.
        
        Args:
            model (str): The AI model identifier.
            
        Raises:
            ValueError: If model is missing.
        """
        if not model:
            raise ValueError("model is required")
        self.model = model

    @property
    def ai_provider(self) -> str:
        """
        Returns the AI provider URL.
        
        Returns:
            str: The AI provider URL.
        """
        return AI_PROVIDER

    def chat(self, body: Dict[str, Any], access_token: str) -> Dict[str, Any]:
        """
        Calls the rNet Ai Provider API.
        
        Args:
            body (Dict[str, Any]): The payload to send to the chat endpoint.
            access_token (str): The access token for authentication.
            
        Returns:
            Dict[str, Any]: The response from the AI provider.
            
        Raises:
            ValueError: If access_token is missing.
        """
        if not access_token: raise ValueError("access_token is required")

        query = urlencode({"access_token": access_token, "model": self.model})
        url = f"{AI_PROVIDER}/ai?{query}"
        
        req = urllib.request.Request(
            url,
            data=json.dumps(body).encode('utf-8'),
            headers={'Content-Type': 'application/json'},
            method='POST'
        )

        try:
            with urllib.request.urlopen(req) as response:
                return json.loads(response.read().decode('utf-8'))
        except urllib.error.HTTPError as e:
            self._handle_error(e)

    def chat_stream(self, body: Dict[str, Any], access_token: str) -> Generator[str, None, None]:
        """
        Calls the rNet Ai Provider API and returns a generator for the response stream.
        
        Args:
            body (Dict[str, Any]): The payload to send to the chat endpoint.
            access_token (str): The access token for authentication.
            
        Yields:
            str: Each chunk of the response stream.
            
        Raises:
            ValueError: If access_token is missing.
        """
        if not access_token: raise ValueError("access_token is required")

        query = urlencode({"access_token": access_token, "model": self.model})
        url = f"{AI_PROVIDER}/ai/stream?{query}"
        
        req = urllib.request.Request(
            url,
            data=json.dumps(body).encode('utf-8'),
            headers={'Content-Type': 'application/json'},
            method='POST'
        )

        try:
            response = urllib.request.urlopen(req)
            for line in response:
                yield line.decode('utf-8')
        except urllib.error.HTTPError as e:
            self._handle_error(e)

    def _handle_error(self, e: urllib.error.HTTPError):
        try:
            error_data = json.loads(e.read().decode('utf-8'))
            msg = error_data.get("error", str(e))
        except:
            msg = str(e)
        raise RuntimeError(f"Request failed: {e.code} - {msg}")

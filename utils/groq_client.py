"""
Groq API client wrapper for all agents.
"""

import os
import time
from groq import Groq


class GroqClient:
    """
    Lightweight wrapper around the Groq Python SDK.
    Supports retry logic and easy model switching.
    """

    DEFAULT_MODEL = "llama-3.3-70b-versatile"

    def __init__(self, api_key: str = None, model: str = None):
        self.api_key = api_key or os.environ.get("GROQ_API_KEY")
        if not self.api_key:
            raise ValueError(
                "Groq API key not found. Set GROQ_API_KEY environment variable or pass api_key."
            )
        self.model = model or self.DEFAULT_MODEL
        self.client = Groq(api_key=self.api_key)

    def chat(
        self,
        system_prompt: str,
        user_message: str,
        temperature: float = 0.3,
        max_tokens: int = 4096,
        retries: int = 3,
    ) -> str:
        """
        Send a chat request to Groq and return the response text.

        Args:
            system_prompt: System instruction for the LLM
            user_message: User-level prompt
            temperature: Sampling temperature (lower = more deterministic)
            max_tokens: Max tokens for response
            retries: Number of retry attempts on failure

        Returns:
            Response text string
        """
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message},
        ]

        for attempt in range(retries):
            try:
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    temperature=temperature,
                    max_tokens=max_tokens,
                )
                return response.choices[0].message.content

            except Exception as e:
                if attempt < retries - 1:
                    wait = 2 ** attempt
                    time.sleep(wait)
                else:
                    raise RuntimeError(f"Groq API call failed after {retries} attempts: {e}") from e

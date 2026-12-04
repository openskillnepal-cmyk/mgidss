from abc import ABC, abstractmethod
from dataclasses import dataclass

import httpx

from app.core.config import get_settings


@dataclass
class AIResponse:
    text: str
    provider: str
    model_name: str
    used_fallback: bool = False
    error: str | None = None


class BaseAIProvider(ABC):
    """Replaceable AI provider interface (local Ollama or future external providers)."""

    provider_name: str = "base"

    @abstractmethod
    def is_available(self) -> bool:
        """Check whether the AI provider is reachable and ready."""

    @abstractmethod
    def generate(self, prompt: str, system_prompt: str | None = None) -> AIResponse:
        """Generate structured/analytical text from prompt."""


class OllamaAIProvider(BaseAIProvider):
    """Local Ollama inference provider using HTTP API."""

    provider_name = "ollama"

    def __init__(self, base_url: str | None = None, model: str | None = None) -> None:
        settings = get_settings()
        self.base_url = (base_url or getattr(settings, "OLLAMA_BASE_URL", "http://localhost:11434")).rstrip("/")
        self.model = model or getattr(settings, "OLLAMA_MODEL", "llama3.1")

    def is_available(self) -> bool:
        try:
            with httpx.Client(timeout=2.0) as client:
                res = client.get(f"{self.base_url}/api/tags")
                return res.status_code == 200
        except Exception:
            return False

    def generate(self, prompt: str, system_prompt: str | None = None) -> AIResponse:
        payload: dict = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
        }
        if system_prompt:
            payload["system"] = system_prompt
        try:
            with httpx.Client(timeout=30.0) as client:
                res = client.post(f"{self.base_url}/api/generate", json=payload)
                res.raise_for_status()
                data = res.json()
                return AIResponse(
                    text=data.get("response", ""),
                    provider=self.provider_name,
                    model_name=self.model,
                )
        except Exception as exc:
            return AIResponse(
                text="",
                provider=self.provider_name,
                model_name=self.model,
                used_fallback=True,
                error=f"Ollama unavailable: {exc}",
            )


class DeterministicNoAIProvider(BaseAIProvider):
    """Graceful fallback when AI is disabled or unavailable (never fabricates content)."""

    provider_name = "deterministic_fallback"

    def is_available(self) -> bool:
        return True

    def generate(self, prompt: str, system_prompt: str | None = None) -> AIResponse:
        return AIResponse(
            text="",
            provider=self.provider_name,
            model_name="none",
            used_fallback=True,
            error=None,
        )


def get_ai_provider(provider_override: str | None = None) -> BaseAIProvider:
    settings = get_settings()
    choice = (provider_override or getattr(settings, "AI_PROVIDER", "none")).lower()
    if choice == "ollama":
        ollama = OllamaAIProvider()
        if ollama.is_available():
            return ollama
    return DeterministicNoAIProvider()

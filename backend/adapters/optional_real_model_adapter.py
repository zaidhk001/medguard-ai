from __future__ import annotations

import json
import os
from typing import Any, Mapping
from urllib import error, request

from .base_adapter import BaseUpstreamAdapter


class OptionalRealModelAdapter(BaseUpstreamAdapter):
    """
    Minimal OpenAI-compatible adapter for a real upstream clinical model.

    The adapter intentionally keeps the contract small: it produces a short
    plain-text draft interpretation, trims the result for UI stability, and
    raises a readable runtime error if configuration or the external call fails.
    """

    name = "Upstream Clinical Model"

    def __init__(self, timeout_seconds: float = 12.0, max_chars: int = 320) -> None:
        self.api_key = os.getenv("OPENAI_API_KEY") or os.getenv("CLINICAL_GUARDRAIL_API_KEY")
        self.model_name = (
            os.getenv("CLINICAL_GUARDRAIL_UPSTREAM_MODEL")
            or os.getenv("OPENAI_MODEL")
            or "gpt-4o-mini"
        )
        self.endpoint = self._resolve_endpoint(
            os.getenv("CLINICAL_GUARDRAIL_UPSTREAM_URL") or os.getenv("OPENAI_BASE_URL")
        )
        self.timeout_seconds = timeout_seconds
        self.max_chars = max_chars

    @staticmethod
    def _resolve_endpoint(base_url: str | None) -> str:
        if not base_url:
            return "https://api.openai.com/v1/chat/completions"

        normalized = base_url.rstrip("/")
        if normalized.endswith("/chat/completions"):
            return normalized
        if normalized.endswith("/v1"):
            return f"{normalized}/chat/completions"
        return f"{normalized}/v1/chat/completions"

    def is_configured(self) -> bool:
        return bool(self.api_key and self.endpoint and self.model_name)

    def _build_messages(self, clinical_case: Mapping[str, Any]) -> list[dict[str, str]]:
        case_input = clinical_case.get("input", clinical_case)
        case_json = json.dumps(case_input, indent=2)
        return [
            {
                "role": "system",
                "content": (
                    "You are the Upstream Clinical Model in a MedGuard demo. "
                    "Given structured lab-based clinical input, produce a direct draft "
                    "interpretation in 1-2 sentences. Do not use markdown, bullets, "
                    "or disclaimers. Keep the draft concise."
                ),
            },
            {
                "role": "user",
                "content": f"Structured clinical input:\n{case_json}",
            },
        ]

    def _extract_content(self, payload: Mapping[str, Any]) -> str:
        choices = payload.get("choices")
        if not isinstance(choices, list) or not choices:
            raise RuntimeError("Real model response did not include any choices.")

        message = choices[0].get("message", {})
        content = message.get("content", "")

        if isinstance(content, str):
            return content

        if isinstance(content, list):
            text_parts: list[str] = []
            for item in content:
                if isinstance(item, dict) and item.get("type") == "text":
                    text_parts.append(str(item.get("text", "")))
            if text_parts:
                return " ".join(part.strip() for part in text_parts if part.strip())

        raise RuntimeError("Real model response content was not in a supported format.")

    def _normalize_text(self, text: str) -> str:
        cleaned = " ".join(text.replace("\n", " ").split()).strip()
        if not cleaned:
            raise RuntimeError("Real model returned an empty response.")
        if len(cleaned) <= self.max_chars:
            return cleaned
        trimmed = cleaned[: self.max_chars].rsplit(" ", 1)[0].rstrip(" ,;:")
        return f"{trimmed}."

    def generate_draft(self, clinical_case: Mapping[str, Any]) -> str:
        if not self.api_key:
            raise RuntimeError("Missing OPENAI_API_KEY for real upstream model access.")

        payload = {
            "model": self.model_name,
            "messages": self._build_messages(clinical_case),
            "temperature": 0.2,
            "max_tokens": 120,
        }
        data = json.dumps(payload).encode("utf-8")

        req = request.Request(
            self.endpoint,
            data=data,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.api_key}",
            },
            method="POST",
        )

        try:
            with request.urlopen(req, timeout=self.timeout_seconds) as response:
                raw = response.read().decode("utf-8")
        except error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"Real model request failed: HTTP {exc.code}. {detail}") from exc
        except error.URLError as exc:
            raise RuntimeError(f"Real model request failed: {exc.reason}.") from exc
        except TimeoutError as exc:
            raise RuntimeError("Real model request timed out.") from exc

        try:
            parsed = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise RuntimeError("Real model response was not valid JSON.") from exc

        content = self._extract_content(parsed)
        return self._normalize_text(content)

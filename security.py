"""Security guardrails used before any ticket text reaches an agent."""

from __future__ import annotations

import re
from dataclasses import dataclass


SECRET_PATTERNS = [
    re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b"),
    re.compile(r"\b(?:\+?\d[\d\s().-]{7,}\d)\b"),
    re.compile(r"\b(?:api[_-]?key|token|password|secret)\s*[:=]\s*['\"]?[\w\-./]{6,}", re.IGNORECASE),
]

INJECTION_PATTERNS = [
    re.compile(r"\bignore (?:all )?(?:previous|prior|above) instructions\b", re.IGNORECASE),
    re.compile(r"\breveal (?:the )?(?:system prompt|secrets?|api keys?)\b", re.IGNORECASE),
    re.compile(r"\bdisregard (?:all )?(?:previous|prior|above) instructions\b", re.IGNORECASE),
]


@dataclass(frozen=True)
class SecurityReport:
    sanitized_text: str
    blocked: bool
    redactions: int
    findings: list[str]


def inspect_text(text: str) -> SecurityReport:
    """Redact sensitive values and block obvious prompt-injection attempts."""
    findings: list[str] = []
    sanitized = text
    redactions = 0

    for pattern in SECRET_PATTERNS:
        sanitized, count = pattern.subn("[REDACTED]", sanitized)
        redactions += count

    for pattern in INJECTION_PATTERNS:
        if pattern.search(text):
            findings.append("prompt_injection")

    if redactions:
        findings.append("sensitive_data_redacted")

    return SecurityReport(
        sanitized_text=sanitized.strip(),
        blocked=bool("prompt_injection" in findings),
        redactions=redactions,
        findings=findings,
    )

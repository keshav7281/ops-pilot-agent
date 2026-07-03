"""Deterministic business logic shared by the demo app, ADK tools, and MCP server."""

from __future__ import annotations

from dataclasses import dataclass, asdict

from .security import inspect_text


ROUTING_POLICY = {
    "billing": {"team": "Finance Ops", "sla": "1 business day"},
    "refund": {"team": "Customer Success", "sla": "4 business hours"},
    "technical": {"team": "Support Engineering", "sla": "2 business hours"},
    "enterprise": {"team": "Account Management", "sla": "1 business hour"},
    "general": {"team": "Support Desk", "sla": "2 business days"},
}

CATEGORY_KEYWORDS = {
    "billing": ["invoice", "billing", "charged", "payment", "receipt"],
    "refund": ["refund", "cancel", "return", "money back"],
    "technical": ["bug", "error", "failed", "broken", "login", "cannot"],
    "enterprise": ["contract", "security review", "procurement", "sla", "enterprise"],
}

URGENT_KEYWORDS = ["urgent", "asap", "immediately", "critical", "blocked", "down"]


@dataclass(frozen=True)
class TicketPlan:
    category: str
    urgency: str
    team: str
    sla: str
    sanitized_request: str
    action_plan: list[str]
    security_findings: list[str]
    blocked: bool

    def to_dict(self) -> dict:
        return asdict(self)


def classify_request(text: str) -> str:
    lowered = text.lower()
    for category, keywords in CATEGORY_KEYWORDS.items():
        if any(keyword in lowered for keyword in keywords):
            return category
    return "general"


def estimate_urgency(text: str) -> str:
    lowered = text.lower()
    if any(keyword in lowered for keyword in URGENT_KEYWORDS):
        return "high"
    return "normal"


def get_policy(category: str) -> dict[str, str]:
    return ROUTING_POLICY.get(category, ROUTING_POLICY["general"])


def build_ticket_plan(text: str) -> TicketPlan:
    security = inspect_text(text)
    category = classify_request(security.sanitized_text)
    urgency = estimate_urgency(security.sanitized_text)
    policy = get_policy(category)

    if security.blocked:
        action_plan = [
            "Do not send this request to the language model.",
            "Escalate to a human reviewer because prompt-injection language was detected.",
            "Keep the sanitized request for audit context.",
        ]
    else:
        action_plan = [
            f"Route the ticket to {policy['team']}.",
            f"Apply SLA target: {policy['sla']}.",
            "Send a short acknowledgement to the customer.",
            "Ask one clarifying question only if the request cannot be resolved from the message.",
        ]

    return TicketPlan(
        category=category,
        urgency=urgency,
        team=policy["team"],
        sla=policy["sla"],
        sanitized_request=security.sanitized_text,
        action_plan=action_plan,
        security_findings=security.findings,
        blocked=security.blocked,
    )

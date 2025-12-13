from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Literal

from jinja2 import Environment, BaseLoader, StrictUndefined


EmailTemplateType = Literal["welcome", "otp"]


@dataclass(frozen=True)
class RenderedEmail:
    subject: str
    text: str | None
    html: str | None


_TEMPLATES: dict[str, dict[str, str]] = {
    "welcome": {
        "subject": "Welcome, {{ name }} 👋",
        "text": "Hi {{ name }},\n\nWelcome to our service!\n\n— Team",
        "html": "<h2>Hi {{ name }} 👋</h2><p>Welcome to our service!</p><p><b>— Team</b></p>",
    },
    "otp": {
        "subject": "Your OTP code",
        "text": "Hi {{ name }},\n\nYour OTP code is: {{ code }}\nExpires in {{ expires_minutes }} minutes.",
        "html": "<h2>OTP</h2><p>Hi {{ name }},</p><h1>{{ code }}</h1><p>Expires in {{ expires_minutes }} minutes.</p>",
    },
}


class EmailTemplateRenderer:
    def __init__(self) -> None:
        self.env = Environment(
            loader=BaseLoader(),
            undefined=StrictUndefined,  # اگر context ناقص باشد سریع خطا بده
            autoescape=True,
        )

    def render(self, template: EmailTemplateType, context: dict[str, Any]) -> RenderedEmail:
        if template not in _TEMPLATES:
            raise ValueError(f"Unknown template: {template}")

        t = _TEMPLATES[template]
        subject = self.env.from_string(t["subject"]).render(**context).strip()
        text = self.env.from_string(t["text"]).render(**context).strip() if "text" in t else None
        html = self.env.from_string(t["html"]).render(**context).strip() if "html" in t else None
        return RenderedEmail(subject=subject, text=text, html=html)

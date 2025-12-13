from __future__ import annotations
from pydantic import BaseModel, EmailStr, Field
from typing import Literal


class WelcomeEmailPayload(BaseModel):
    type: Literal["welcome"] = "welcome"
    to: EmailStr
    name: str = Field(min_length=1)


class OTPEmailPayload(BaseModel):
    type: Literal["otp"] = "otp"
    to: EmailStr
    name: str = Field(min_length=1)
    code: str = Field(min_length=4, max_length=10)
    expires_minutes: int = Field(ge=1, le=60)


EmailMessagePayload = WelcomeEmailPayload | OTPEmailPayload
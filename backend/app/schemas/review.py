from pydantic import BaseModel, Field


class VerificationRequest(BaseModel):
    confirmed: bool
    notes: str | None = Field(default=None, max_length=2000)

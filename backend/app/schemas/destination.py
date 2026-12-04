from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class DestinationCreate(BaseModel):
    name: str = Field(min_length=2, max_length=200)
    slug: str = Field(
        min_length=2,
        max_length=220,
        pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$",
    )
    description: str = Field(min_length=10)
    country: str = Field(min_length=2, max_length=100)
    region: str | None = Field(default=None, max_length=120)
    city: str | None = Field(default=None, max_length=120)
    source_urls: list[str] = Field(default_factory=list)


class DestinationUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=200)
    slug: str | None = Field(
        default=None,
        min_length=2,
        max_length=220,
        pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$",
    )
    description: str | None = Field(default=None, min_length=10)
    country: str | None = Field(default=None, min_length=2, max_length=100)
    region: str | None = Field(default=None, max_length=120)
    city: str | None = Field(default=None, max_length=120)
    source_urls: list[str] | None = None


class DestinationVerificationRequest(BaseModel):
    confirmed: bool


class DestinationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    slug: str
    description: str
    country: str
    region: str | None
    city: str | None
    status: str
    verification_status: str
    source_urls: list[str]
    created_at: datetime
    updated_at: datetime

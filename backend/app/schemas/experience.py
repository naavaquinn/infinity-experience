from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class ExperienceDestinationSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    slug: str
    country: str
    region: str | None


class ExperienceCreate(BaseModel):
    destination_id: UUID
    title: str = Field(min_length=3, max_length=200)
    slug: str = Field(min_length=3, max_length=220, pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
    summary: str = Field(min_length=10, max_length=500)
    description: str | None = None
    source_urls: list[str] = Field(default_factory=list)
    sort_order: int = 0


class ExperienceUpdate(BaseModel):
    destination_id: UUID | None = None
    title: str | None = Field(default=None, min_length=3, max_length=200)
    slug: str | None = Field(default=None, min_length=3, max_length=220, pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
    summary: str | None = Field(default=None, min_length=10, max_length=500)
    description: str | None = None
    source_urls: list[str] | None = None
    sort_order: int | None = None


class ExperienceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    destination_id: UUID
    title: str
    slug: str
    summary: str
    description: str | None
    status: str
    verification_status: str
    source_urls: list[str]
    sort_order: int
    created_at: datetime
    updated_at: datetime
    destination: ExperienceDestinationSummary

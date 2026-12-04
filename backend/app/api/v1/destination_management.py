from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.api.dependencies import require_roles
from app.core.database import get_db
from app.models.destination import Destination
from app.models.experience import Experience
from app.models.user import User
from app.schemas.destination import (
    DestinationCreate,
    DestinationResponse,
    DestinationUpdate,
    DestinationVerificationRequest,
)

router = APIRouter(prefix="/management/destinations", tags=["Destination Management"])

Database = Annotated[Session, Depends(get_db)]
ContentManager = Annotated[
    User, Depends(require_roles("super_admin", "admin", "content_manager"))
]
Reviewer = Annotated[
    User, Depends(require_roles("super_admin", "admin"))
]


@router.get("", response_model=list[DestinationResponse])
def list_destinations(
    db: Database,
    user: ContentManager,
    search: str | None = Query(default=None),
):
    statement = select(Destination).order_by(Destination.name)

    if search:
        term = f"%{search.strip()}%"
        statement = statement.where(
            or_(
                Destination.name.ilike(term),
                Destination.country.ilike(term),
                Destination.region.ilike(term),
                Destination.city.ilike(term),
            )
        )

    return db.scalars(statement).all()


@router.post(
    "",
    response_model=DestinationResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_destination(
    payload: DestinationCreate,
    db: Database,
    user: ContentManager,
):
    existing = db.scalar(
        select(Destination).where(Destination.slug == payload.slug)
    )
    if existing:
        raise HTTPException(status_code=409, detail="Destination slug already exists")

    destination = Destination(
        **payload.model_dump(),
        status="draft",
        verification_status="pending_review",
    )
    db.add(destination)
    db.commit()
    db.refresh(destination)
    return destination


@router.get("/{destination_id}", response_model=DestinationResponse)
def get_destination(
    destination_id: UUID,
    db: Database,
    user: ContentManager,
):
    destination = db.get(Destination, destination_id)
    if not destination:
        raise HTTPException(status_code=404, detail="Destination not found")
    return destination


@router.patch("/{destination_id}", response_model=DestinationResponse)
def update_destination(
    destination_id: UUID,
    payload: DestinationUpdate,
    db: Database,
    user: ContentManager,
):
    destination = db.get(Destination, destination_id)
    if not destination:
        raise HTTPException(status_code=404, detail="Destination not found")

    changes = payload.model_dump(exclude_unset=True)

    if "slug" in changes and changes["slug"] != destination.slug:
        existing = db.scalar(
            select(Destination).where(Destination.slug == changes["slug"])
        )
        if existing:
            raise HTTPException(
                status_code=409,
                detail="Destination slug already exists",
            )

    for field, value in changes.items():
        if value is not None:
            setattr(destination, field, value)

    destination.status = "draft"
    destination.verification_status = "pending_review"

    db.commit()
    db.refresh(destination)
    return destination


@router.post(
    "/{destination_id}/verify",
    response_model=DestinationResponse,
)
def verify_destination(
    destination_id: UUID,
    payload: DestinationVerificationRequest,
    db: Database,
    user: Reviewer,
):
    destination = db.get(Destination, destination_id)
    if not destination:
        raise HTTPException(status_code=404, detail="Destination not found")

    if not payload.confirmed:
        raise HTTPException(
            status_code=400,
            detail="Reviewer confirmation is required",
        )

    if not destination.source_urls:
        raise HTTPException(
            status_code=400,
            detail="Add source URLs before verification",
        )

    destination.verification_status = "verified"
    db.commit()
    db.refresh(destination)
    return destination


@router.post("/{destination_id}/publish", response_model=DestinationResponse)
def publish_destination(
    destination_id: UUID,
    db: Database,
    user: Reviewer,
):
    destination = db.get(Destination, destination_id)
    if not destination:
        raise HTTPException(status_code=404, detail="Destination not found")

    if destination.verification_status != "verified":
        raise HTTPException(
            status_code=400,
            detail="Destination must be verified before publishing",
        )

    destination.status = "published"
    db.commit()
    db.refresh(destination)
    return destination


@router.post("/{destination_id}/unpublish", response_model=DestinationResponse)
def unpublish_destination(
    destination_id: UUID,
    db: Database,
    user: Reviewer,
):
    destination = db.get(Destination, destination_id)
    if not destination:
        raise HTTPException(status_code=404, detail="Destination not found")

    destination.status = "draft"
    db.commit()
    db.refresh(destination)
    return destination


@router.delete("/{destination_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_destination(
    destination_id: UUID,
    db: Database,
    user: Reviewer,
):
    destination = db.get(Destination, destination_id)
    if not destination:
        raise HTTPException(status_code=404, detail="Destination not found")

    linked_experience = db.scalar(
        select(Experience.id)
        .where(Experience.destination_id == destination_id)
        .limit(1)
    )
    if linked_experience:
        raise HTTPException(
            status_code=409,
            detail="Cannot delete a destination that has linked experiences",
        )

    db.delete(destination)
    db.commit()

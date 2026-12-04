from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.dependencies import require_roles
from app.core.database import get_db
from app.models import Destination, User
from app.schemas.destination import (
    DestinationCreate,
    DestinationResponse,
    DestinationStatus,
    DestinationUpdate,
)

router = APIRouter(prefix="/destinations", tags=["Destinations"])

Database = Annotated[Session, Depends(get_db)]

ContentManager = Annotated[
    User,
    Depends(require_roles("super_admin", "admin", "content_manager")),
]


@router.post(
    "",
    response_model=DestinationResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_destination(
    payload: DestinationCreate,
    db: Database,
    current_user: ContentManager,
):
    existing = db.scalar(
        select(Destination).where(Destination.slug == payload.slug)
    )

    if existing:
        raise HTTPException(
            status_code=409,
            detail="A destination with this slug already exists.",
        )

    destination = Destination(**payload.model_dump())
    db.add(destination)

    try:
        db.commit()
        db.refresh(destination)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Could not create destination.",
        )

    return destination


@router.get("", response_model=list[DestinationResponse])
def list_destinations(
    db: Database,
    search: str | None = None,
    country: str | None = None,
    destination_status: Annotated[
        DestinationStatus | None, Query(alias="status")
    ] = None,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
):
    if destination_status not in (None, "published"):
        raise HTTPException(
            status_code=422,
            detail="Public catalogue only supports published destinations.",
        )

    statement = select(Destination).where(
        Destination.status == "published",
        Destination.verification_status == "verified",
    )

    if search:
        term = f"%{search.strip()}%"
        statement = statement.where(
            or_(
                Destination.name.ilike(term),
                Destination.city.ilike(term),
                Destination.country.ilike(term),
            )
        )

    if country:
        statement = statement.where(
            Destination.country.ilike(country.strip())
        )

    statement = statement.order_by(Destination.created_at.desc())
    statement = statement.offset(offset).limit(limit)

    return db.scalars(statement).all()


@router.get("/{destination_id}", response_model=DestinationResponse)
def get_destination(destination_id: UUID, db: Database):
    destination = db.scalar(
        select(Destination).where(
            Destination.id == destination_id,
            Destination.status == "published",
            Destination.verification_status == "verified",
        )
    )

    if destination is None:
        raise HTTPException(status_code=404, detail="Destination not found.")

    return destination


@router.patch("/{destination_id}", response_model=DestinationResponse)
def update_destination(
    destination_id: UUID,
    payload: DestinationUpdate,
    db: Database,
    current_user: ContentManager,
):
    destination = db.get(Destination, destination_id)

    if destination is None:
        raise HTTPException(status_code=404, detail="Destination not found.")

    changes = payload.model_dump(exclude_unset=True)

    required_fields = {"name", "slug", "country", "status"}
    if any(changes.get(field, "not-set") is None for field in required_fields):
        raise HTTPException(
            status_code=422,
            detail="Name, slug, country and status cannot be null.",
        )

    if "slug" in changes:
        existing = db.scalar(
            select(Destination).where(
                Destination.slug == changes["slug"],
                Destination.id != destination_id,
            )
        )
        if existing:
            raise HTTPException(
                status_code=409,
                detail="A destination with this slug already exists.",
            )

    for field, value in changes.items():
        setattr(destination, field, value)

    try:
        db.commit()
        db.refresh(destination)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Could not update destination.",
        )

    return destination


@router.delete(
    "/{destination_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_destination(
    destination_id: UUID,
    db: Database,
    current_user: ContentManager,
):
    destination = db.get(Destination, destination_id)

    if destination is None:
        raise HTTPException(status_code=404, detail="Destination not found.")

    db.delete(destination)
    db.commit()

    return Response(status_code=status.HTTP_204_NO_CONTENT)

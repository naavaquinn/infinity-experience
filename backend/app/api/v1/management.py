from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from app.api.dependencies import require_roles
from app.core.database import get_db
from app.models import Destination, Experience, ExperienceReview, User
from app.schemas.experience import (
    ExperienceCreate,
    ExperienceResponse,
    ExperienceUpdate,
)
from app.schemas.review import VerificationRequest

router = APIRouter(prefix="/management/experiences", tags=["Experience Management"])

Database = Annotated[Session, Depends(get_db)]
ContentManager = Annotated[
    User, Depends(require_roles("super_admin", "admin", "content_manager"))
]
Reviewer = Annotated[
    User, Depends(require_roles("super_admin", "admin"))
]


def load_experience(db: Session, experience_id: UUID) -> Experience:
    statement = (
        select(Experience)
        .options(selectinload(Experience.destination))
        .where(Experience.id == experience_id)
    )
    experience = db.scalar(statement)
    if experience is None:
        raise HTTPException(status_code=404, detail="Experience not found")
    return experience


@router.get("", response_model=list[ExperienceResponse])
def management_list_experiences(
    db: Database,
    current_user: ContentManager,
):
    statement = (
        select(Experience)
        .options(selectinload(Experience.destination))
        .order_by(Experience.created_at.desc())
    )
    return db.scalars(statement).all()


@router.post("", response_model=ExperienceResponse, status_code=status.HTTP_201_CREATED)
def create_experience(
    payload: ExperienceCreate,
    db: Database,
    current_user: ContentManager,
):
    destination = db.get(Destination, payload.destination_id)
    if destination is None:
        raise HTTPException(status_code=404, detail="Destination not found")

    experience = Experience(
        **payload.model_dump(),
        status="draft",
        verification_status="pending_review",
    )
    db.add(experience)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="An experience with this slug already exists")

    return load_experience(db, experience.id)


@router.patch("/{experience_id}", response_model=ExperienceResponse)
def update_experience(
    experience_id: UUID,
    payload: ExperienceUpdate,
    db: Database,
    current_user: ContentManager,
):
    experience = load_experience(db, experience_id)
    changes = payload.model_dump(exclude_unset=True)

    if "destination_id" in changes:
        destination = db.get(Destination, changes["destination_id"])
        if destination is None:
            raise HTTPException(status_code=404, detail="Destination not found")

    for field, value in changes.items():
        setattr(experience, field, value)

    # Any content edit requires a fresh review.
    if changes:
        experience.status = "draft"
        experience.verification_status = "pending_review"

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="An experience with this slug already exists")

    return load_experience(db, experience_id)


@router.post("/{experience_id}/verify", response_model=ExperienceResponse)
def verify_experience(
    experience_id: UUID,
    payload: VerificationRequest,
    db: Database,
    current_user: Reviewer,
):
    experience = load_experience(db, experience_id)

    if not payload.confirmed:
        raise HTTPException(
            status_code=400,
            detail="Explicit reviewer confirmation is required",
        )

    if not experience.source_urls:
        raise HTTPException(
            status_code=400,
            detail="Add source URLs before verifying this experience",
        )

    review = ExperienceReview(
        experience_id=experience.id,
        reviewer_id=current_user.id,
        reviewer_email=current_user.email,
        action="verified",
        confirmed=True,
        notes=payload.notes,
        source_urls_snapshot=list(experience.source_urls),
    )

    experience.verification_status = "verified"
    db.add(review)
    db.commit()
    return load_experience(db, experience_id)


@router.post("/{experience_id}/publish", response_model=ExperienceResponse)
def publish_experience(
    experience_id: UUID,
    db: Database,
    current_user: Reviewer,
):
    experience = load_experience(db, experience_id)

    if experience.verification_status != "verified":
        raise HTTPException(
            status_code=400,
            detail="Verify the experience before publishing it",
        )

    experience.status = "published"
    db.commit()
    return load_experience(db, experience_id)


@router.post("/{experience_id}/unpublish", response_model=ExperienceResponse)
def unpublish_experience(
    experience_id: UUID,
    db: Database,
    current_user: Reviewer,
):
    experience = load_experience(db, experience_id)
    experience.status = "draft"
    db.commit()
    return load_experience(db, experience_id)


@router.delete("/{experience_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_experience(
    experience_id: UUID,
    db: Database,
    current_user: ContentManager,
):
    experience = db.get(Experience, experience_id)
    if experience is None:
        raise HTTPException(status_code=404, detail="Experience not found")

    db.delete(experience)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)

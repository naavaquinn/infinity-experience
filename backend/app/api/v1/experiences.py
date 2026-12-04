from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.database import get_db
from app.models import Experience
from app.schemas.experience import ExperienceResponse

router = APIRouter(
    prefix="/experiences",
    tags=["Experiences"],
)


@router.get("", response_model=list[ExperienceResponse])
def list_experiences(
    destination_slug: str | None = Query(default=None),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    statement = (
        select(Experience)
        .options(selectinload(Experience.destination))
        .where(
            Experience.status == "published",
            Experience.verification_status == "verified",
        )
    )

    if destination_slug:
        statement = statement.join(Experience.destination).where(
            Experience.destination.has(slug=destination_slug)
        )

    statement = (
        statement
        .order_by(Experience.sort_order, Experience.title)
        .offset(offset)
        .limit(limit)
    )

    return db.scalars(statement).all()


@router.get("/{slug}", response_model=ExperienceResponse)
def get_experience(
    slug: str,
    db: Session = Depends(get_db),
):
    statement = (
        select(Experience)
        .options(selectinload(Experience.destination))
        .where(
            Experience.slug == slug,
            Experience.status == "published",
            Experience.verification_status == "verified",
        )
    )

    experience = db.scalar(statement)

    if experience is None:
        raise HTTPException(
            status_code=404,
            detail="Experience not found",
        )

    return experience

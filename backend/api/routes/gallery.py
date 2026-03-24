"""
Gallery API routes - handles public gallery and app browsing
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from pydantic import BaseModel
from typing import Optional, List
import logging

from db.database import get_db
from models.models import ForgedApp, User

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/gallery", tags=["Gallery"])


class GalleryAppResponse(BaseModel):
    """Response model for gallery app listing"""
    id: str
    name: str
    description: str
    category: Optional[str] = None
    author_name: str
    author_avatar: Optional[str] = None
    forks_count: int
    likes_count: int
    created_at: str
    status: str


class GalleryResponse(BaseModel):
    """Paginated gallery response"""
    apps: List[GalleryAppResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


@router.get("", response_model=GalleryResponse)
async def get_gallery(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    category: Optional[str] = None,
    search: Optional[str] = None,
    sort_by: str = Query("recent", regex="^(recent|popular)$"),
    db: AsyncSession = Depends(get_db)
):
    """
    Get public gallery apps with pagination, filtering, and sorting.
    """
    try:
        # Build base query
        query = select(ForgedApp).where(ForgedApp.is_public == True)

        # Filter by category
        if category:
            query = query.where(ForgedApp.category == category)

        # Search
        if search:
            search_pattern = f"%{search}%"
            query = query.where(
                (ForgedApp.name.ilike(search_pattern)) |
                (ForgedApp.description.ilike(search_pattern))
            )

        # Count total
        count_query = select(func.count()).select_from(ForgedApp).where(ForgedApp.is_public == True)
        if category:
            count_query = count_query.where(ForgedApp.category == category)
        if search:
            count_query = count_query.where(
                (ForgedApp.name.ilike(f"%{search}%")) |
                (ForgedApp.description.ilike(f"%{search}%"))
            )

        count_result = await db.execute(count_query)
        total = count_result.scalar() or 0

        # Apply sorting
        if sort_by == "popular":
            query = query.order_by(ForgedApp.forks_count.desc())
        else:
            query = query.order_by(ForgedApp.created_at.desc())

        # Apply pagination
        offset = (page - 1) * page_size
        query = query.offset(offset).limit(page_size)

        result = await db.execute(query)
        apps = result.scalars().all()

        # Get author info for each app
        app_responses = []
        for app in apps:
            author_query = select(User).where(User.id == app.author_id)
            author_result = await db.execute(author_query)
            author = author_result.scalar_one_or_none()

            app_responses.append(GalleryAppResponse(
                id=app.id,
                name=app.name,
                description=app.description or "",
                category=app.category,
                author_name=author.name if author else "Anonymous",
                author_avatar=author.avatar_url if author else None,
                forks_count=app.forks_count,
                likes_count=app.likes_count,
                created_at=app.created_at.isoformat() if app.created_at else "",
                status=app.status
            ))

        total_pages = (total + page_size - 1) // page_size

        return GalleryResponse(
            apps=app_responses,
            total=total,
            page=page,
            page_size=page_size,
            total_pages=total_pages
        )

    except Exception as e:
        logger.error(f"Error fetching gallery: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/categories")
async def get_categories(db: AsyncSession = Depends(get_db)):
    """Get all available categories with counts"""
    try:
        query = select(
            ForgedApp.category,
            func.count(ForgedApp.id).label("count")
        ).where(
            ForgedApp.is_public == True,
            ForgedApp.category.isnot(None)
        ).group_by(ForgedApp.category)

        result = await db.execute(query)
        categories = [{"category": row[0], "count": row[1]} for row in result.all()]

        return {"categories": categories}

    except Exception as e:
        logger.error(f"Error fetching categories: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{app_id}/fork")
async def fork_app(
    app_id: str,
    user_id: str,
    db: AsyncSession = Depends(get_db)
):
    """Fork an app from the gallery"""
    try:
        # Get original app
        result = await db.execute(select(ForgedApp).where(ForgedApp.id == app_id))
        original_app = result.scalar_one_or_none()

        if not original_app:
            raise HTTPException(status_code=404, detail="App not found")

        # Create forked app
        import uuid
        new_app = ForgedApp(
            id=str(uuid.uuid4()),
            name=f"{original_app.name} (Fork)",
            description=original_app.description,
            prompt=original_app.prompt,
            code=original_app.code,
            status="ready",
            category=original_app.category,
            forked_from=original_app.id,
            author_id=user_id
        )

        # Increment fork count
        original_app.forks_count += 1

        db.add(new_app)
        await db.commit()

        return {
            "success": True,
            "id": new_app.id,
            "message": f"App forked successfully from {original_app.name}"
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error forking app: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{app_id}/like")
async def like_app(
    app_id: str,
    db: AsyncSession = Depends(get_db)
):
    """Like an app"""
    try:
        result = await db.execute(select(ForgedApp).where(ForgedApp.id == app_id))
        app = result.scalar_one_or_none()

        if not app:
            raise HTTPException(status_code=404, detail="App not found")

        app.likes_count += 1
        await db.commit()

        return {"success": True, "likes_count": app.likes_count}

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error liking app: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

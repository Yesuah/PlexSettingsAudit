from fastapi import APIRouter, Depends, Query
from ..domain.media import Movie, RecentShow
from ..services.recent_service import RecentService
from .deps import get_recent_service

router = APIRouter(prefix="/recent", tags=["recent"])


@router.get("/tv", response_model=list[RecentShow])
async def recent_tv(
    limit: int = Query(12, ge=1, le=50, description="Number of shows"),
    service: RecentService = Depends(get_recent_service),
) -> list[RecentShow]:
    return await service.recent_tv(limit)


@router.get("/movies", response_model=list[Movie])
async def recent_movies(
    limit: int = Query(12, ge=1, le=50, description="Number of movies"),
    service: RecentService = Depends(get_recent_service),
) -> list[Movie]:
    return await service.recent_movies(limit)

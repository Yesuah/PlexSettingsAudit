from fastapi import APIRouter, Depends
from ..domain.media import ShowPreferences, ShowPreferencesResponse
from ..services.preferences_service import PreferencesService
from .deps import get_preferences_service

router = APIRouter(tags=["preferences"])


@router.get("/shows/{show_id}/preferences", response_model=ShowPreferencesResponse)
async def get_show_preferences(
    show_id: str,
    service: PreferencesService = Depends(get_preferences_service),
) -> ShowPreferencesResponse:
    return await service.get(show_id)


@router.put("/shows/{show_id}/preferences", response_model=ShowPreferencesResponse)
async def set_show_preferences(
    show_id: str,
    body: ShowPreferences,
    service: PreferencesService = Depends(get_preferences_service),
) -> ShowPreferencesResponse:
    return await service.set(show_id, body)

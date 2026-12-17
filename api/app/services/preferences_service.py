"""
Per-show playback defaults, stored by Plex itself (the same settings as Edit → Advanced
on a show in Plex: "Preferred audio language", "Preferred subtitle language" and
"Auto-select subtitle mode").

Plex applies them whenever it picks tracks for an episode of the show, including episodes
added later, so nothing here has to watch for new episodes. Episodes where a track was
picked by hand keep that pick. Left at "Account default", Plex uses the account's own
language settings, i.e. the show gets no special treatment.
"""
from ..data.plex_client import PlexClient
from ..data.plex_parser import parse_show_preferences
from ..domain.media import ShowPreferences, ShowPreferencesResponse


class PreferencesService:
    def __init__(self, client: PlexClient) -> None:
        self._client = client

    async def get(self, show_rating_key: str) -> ShowPreferencesResponse:
        data = await self._client.get(
            f"/library/metadata/{show_rating_key}", includePreferences=1
        )
        raw = (data.get("MediaContainer", {}).get("Metadata") or [{}])[0]
        return parse_show_preferences(raw)

    async def set(self, show_rating_key: str, prefs: ShowPreferences) -> ShowPreferencesResponse:
        await self._client.put(
            f"/library/metadata/{show_rating_key}/prefs",
            audioLanguage=prefs.audio_language,
            subtitleLanguage=prefs.subtitle_language,
            subtitleMode=prefs.subtitle_mode,
        )
        return await self.get(show_rating_key)

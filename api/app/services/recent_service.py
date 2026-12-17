import time
from ..data.plex_client import PlexClient
from ..data.plex_parser import parse_movie, parse_recent_shows
from ..domain.media import Movie, RecentShow
from .search_service import MOVIE_SECTION, TV_SECTION

# How many of the newest episodes to look at when grouping them by show. A season
# dropped in at once (20+ episodes) still leaves room for the other recent shows.
EPISODE_WINDOW = 200
WEEK_SECONDS = 7 * 24 * 3600


class RecentService:
    def __init__(self, client: PlexClient) -> None:
        self._client = client

    async def recent_tv(self, limit: int) -> list[RecentShow]:
        data = await self._client.get(
            f"/library/sections/{TV_SECTION}/all",
            type=4,  # episodes
            sort="addedAt:desc",
            **{"X-Plex-Container-Start": 0, "X-Plex-Container-Size": EPISODE_WINDOW},
        )
        episodes = data.get("MediaContainer", {}).get("Metadata") or []
        return parse_recent_shows(episodes, limit, week_start=int(time.time()) - WEEK_SECONDS)

    async def recent_movies(self, limit: int) -> list[Movie]:
        data = await self._client.get(
            f"/library/sections/{MOVIE_SECTION}/all",
            type=1,
            sort="addedAt:desc",
            **{"X-Plex-Container-Start": 0, "X-Plex-Container-Size": limit},
        )
        items = data.get("MediaContainer", {}).get("Metadata") or []
        return [parse_movie(item) for item in items]

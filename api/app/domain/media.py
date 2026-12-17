from enum import Enum
from pydantic import BaseModel, Field, computed_field
from .streams import AudioTrack, SubtitleTrack

# Plex language tags such as en-US, es-419, zh-CN; empty means "Account default".
_LANGUAGE_PATTERN = r"^$|^[a-z]{2,3}(-[A-Za-z0-9]{2,4})?$"


class MediaType(str, Enum):
    tv = "tv"
    movie = "movie"


class EpisodeStatus(str, Enum):
    good = "good"  # has English audio
    warn = "warn"  # no English audio, but has English subtitles
    bad = "bad"    # no English audio or subtitles


class Show(BaseModel):
    rating_key: str
    title: str
    year: int | None = None
    thumb: str | None = None
    leaf_count: int = 0


class Season(BaseModel):
    rating_key: str
    show_rating_key: str
    title: str
    index: int


class Episode(BaseModel):
    rating_key: str
    season_rating_key: str
    show_rating_key: str
    title: str
    season_index: int
    episode_index: int
    part_id: str
    audio_tracks: list[AudioTrack] = []
    subtitle_tracks: list[SubtitleTrack] = []

    @computed_field
    @property
    def code(self) -> str:
        return f"S{self.season_index:02d}E{self.episode_index:02d}"

    @computed_field
    @property
    def status(self) -> EpisodeStatus:
        if any(t.is_english for t in self.audio_tracks):
            return EpisodeStatus.good
        if any(t.is_english for t in self.subtitle_tracks):
            return EpisodeStatus.warn
        return EpisodeStatus.bad

    @computed_field
    @property
    def active_subtitle(self) -> SubtitleTrack | None:
        return next((t for t in self.subtitle_tracks if t.selected), None)


class Movie(BaseModel):
    rating_key: str
    title: str
    year: int | None = None
    thumb: str | None = None
    added_at: int | None = None  # Unix seconds
    part_id: str
    audio_tracks: list[AudioTrack] = []
    subtitle_tracks: list[SubtitleTrack] = []

    @computed_field
    @property
    def active_subtitle(self) -> SubtitleTrack | None:
        return next((t for t in self.subtitle_tracks if t.selected), None)


class RecentShow(BaseModel):
    """A show with newly added episodes, for the home page."""
    show: Show
    latest_code: str      # the episode added most recently, e.g. S01E05
    latest_added_at: int  # Unix seconds
    week_count: int       # episodes added in the last 7 days
    week_first_code: str | None = None  # lowest of those, by season/episode
    week_last_code: str | None = None   # highest of those


class PreferenceOption(BaseModel):
    value: str
    label: str


class ShowPreferences(BaseModel):
    """Plex's own per-show playback defaults (Edit → Advanced in Plex).

    Empty string / "-1" mean "Account default", i.e. Plex does nothing special.
    """
    audio_language: str = Field("", pattern=_LANGUAGE_PATTERN)
    subtitle_language: str = Field("", pattern=_LANGUAGE_PATTERN)
    subtitle_mode: str = Field("-1", pattern=r"^(-1|0|1|2)$")


class ShowPreferenceOptions(BaseModel):
    audio_languages: list[PreferenceOption] = []
    subtitle_languages: list[PreferenceOption] = []
    subtitle_modes: list[PreferenceOption] = []


class ShowPreferencesResponse(BaseModel):
    preferences: ShowPreferences
    options: ShowPreferenceOptions

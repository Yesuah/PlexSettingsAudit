"""
Converts raw Plex JSON responses into domain models.
All parsing of MediaContainer responses lives here so services stay clean.
"""
from ..domain.media import (
    Episode,
    Movie,
    PreferenceOption,
    RecentShow,
    Show,
    ShowPreferenceOptions,
    ShowPreferences,
    ShowPreferencesResponse,
)
from ..domain.streams import AudioTrack, StreamType, SubtitleTrack


def parse_show(raw: dict) -> Show:
    return Show(
        rating_key=str(raw["ratingKey"]),
        title=raw.get("title", ""),
        year=raw.get("year"),
        thumb=raw.get("thumb"),
        leaf_count=raw.get("leafCount", 0),
    )


def parse_movie(raw: dict) -> Movie:
    part = _first_part(raw)
    streams = _streams(part)
    return Movie(
        rating_key=str(raw["ratingKey"]),
        title=raw.get("title", ""),
        year=raw.get("year"),
        thumb=raw.get("thumb"),
        added_at=raw.get("addedAt"),
        part_id=str(part["id"]) if part else "",
        audio_tracks=[_parse_audio(s) for s in streams if s.get("streamType") == StreamType.audio],
        subtitle_tracks=[_parse_subtitle(s) for s in streams if s.get("streamType") == StreamType.subtitle],
    )


def parse_recent_shows(raw_episodes: list[dict], limit: int, week_start: int) -> list[RecentShow]:
    """Group episodes (newest first) by show, keeping the shows in order of their newest episode.
    week_start (Unix seconds) marks which episodes count as added "this week"."""
    groups: dict[str, list[dict]] = {}
    for ep in raw_episodes:
        key = str(ep.get("grandparentRatingKey", ""))
        if not key:
            continue
        if key not in groups:
            if len(groups) >= limit:
                continue
            groups[key] = []
        groups[key].append(ep)

    recent: list[RecentShow] = []
    for key, eps in groups.items():
        newest = max(eps, key=lambda e: e.get("addedAt", 0))
        this_week = sorted(
            (e for e in eps if e.get("addedAt", 0) >= week_start),
            key=lambda e: (e.get("parentIndex", 0), e.get("index", 0)),
        )
        recent.append(
            RecentShow(
                show=Show(
                    rating_key=key,
                    title=newest.get("grandparentTitle", ""),
                    thumb=newest.get("grandparentThumb"),
                ),
                latest_code=_episode_code(newest),
                latest_added_at=newest.get("addedAt", 0),
                week_count=len(this_week),
                week_first_code=_episode_code(this_week[0]) if this_week else None,
                week_last_code=_episode_code(this_week[-1]) if this_week else None,
            )
        )
    return recent


def parse_show_preferences(raw: dict) -> ShowPreferencesResponse:
    """Reads the three playback settings from a show fetched with includePreferences=1."""
    settings = {s.get("id"): s for s in (raw.get("Preferences") or {}).get("Setting") or []}

    def value(name: str, default: str) -> str:
        setting = settings.get(name)
        return str(setting.get("value", default)) if setting else default

    return ShowPreferencesResponse(
        preferences=ShowPreferences(
            audio_language=value("audioLanguage", ""),
            subtitle_language=value("subtitleLanguage", ""),
            subtitle_mode=value("subtitleMode", "-1"),
        ),
        options=ShowPreferenceOptions(
            audio_languages=_enum_options(settings.get("audioLanguage")),
            subtitle_languages=_enum_options(settings.get("subtitleLanguage")),
            subtitle_modes=_enum_options(settings.get("subtitleMode")),
        ),
    )


def parse_episode(raw: dict) -> Episode:
    part = _first_part(raw)
    streams = _streams(part)
    return Episode(
        rating_key=str(raw["ratingKey"]),
        season_rating_key=str(raw.get("parentRatingKey", "")),
        show_rating_key=str(raw.get("grandparentRatingKey", "")),
        title=raw.get("title", ""),
        season_index=raw.get("parentIndex", 0),
        episode_index=raw.get("index", 0),
        part_id=str(part["id"]) if part else "",
        audio_tracks=[_parse_audio(s) for s in streams if s.get("streamType") == StreamType.audio],
        subtitle_tracks=[_parse_subtitle(s) for s in streams if s.get("streamType") == StreamType.subtitle],
    )


# --- private helpers ---

def _episode_code(raw: dict) -> str:
    return f"S{raw.get('parentIndex', 0):02d}E{raw.get('index', 0):02d}"


def _enum_options(setting: dict | None) -> list[PreferenceOption]:
    """Plex sends choices as 'value:label|value:label'. Its language list starts with a
    few languages (common ones, or the show's own, e.g. 'en' English) and then repeats them
    in the full list (e.g. 'en-US' English). Keep one entry per label, in Plex's order,
    preferring the one that is currently saved."""
    if not setting:
        return []
    current = str(setting.get("value", ""))
    by_label: dict[str, PreferenceOption] = {}
    for item in (setting.get("enumValues") or "").split("|"):
        value, _, label = item.partition(":")
        label = label or value
        if label not in by_label or value == current:
            by_label[label] = PreferenceOption(value=value, label=label)
    return list(by_label.values())


def _first_part(raw: dict) -> dict | None:
    media = raw.get("Media") or []
    if not media:
        return None
    parts = media[0].get("Part") or []
    return parts[0] if parts else None


def _streams(part: dict | None) -> list[dict]:
    if not part:
        return []
    return part.get("Stream") or []


def _parse_audio(raw: dict) -> AudioTrack:
    return AudioTrack(
        id=str(raw.get("id", "")),
        codec=raw.get("codec"),
        language=raw.get("language"),
        language_code=raw.get("languageCode"),
        language_tag=raw.get("languageTag"),
        display_title=raw.get("displayTitle"),
        selected=bool(raw.get("selected", 0)),
        forced=bool(raw.get("forced", 0)),
        channels=raw.get("channels"),
    )


def _parse_subtitle(raw: dict) -> SubtitleTrack:
    return SubtitleTrack(
        id=str(raw.get("id", "")),
        codec=raw.get("codec"),
        language=raw.get("language"),
        language_code=raw.get("languageCode"),
        language_tag=raw.get("languageTag"),
        display_title=raw.get("displayTitle"),
        selected=bool(raw.get("selected", 0)),
        forced=bool(raw.get("forced", 0)),
        title=raw.get("title"),
    )

import type {
  Show,
  Episode,
  Movie,
  RecentShow,
  ShowPreferences,
  ShowPreferencesResponse,
} from '@/types'

const BASE = '/api'

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, options)
  if (!res.ok) throw new Error(`${res.status} ${res.statusText}`)
  return res.json() as Promise<T>
}

export const api = {
  searchTV: (q: string) =>
    request<Show[]>(`/search/tv?q=${encodeURIComponent(q)}`),

  searchMovies: (q: string) =>
    request<Movie[]>(`/search/movies?q=${encodeURIComponent(q)}`),

  getEpisodes: (showId: string) =>
    request<Episode[]>(`/shows/${showId}/episodes`),

  getMovie: (movieId: string) =>
    request<Movie>(`/movies/${movieId}`),

  recentTV: (limit = 12) =>
    request<RecentShow[]>(`/recent/tv?limit=${limit}`),

  recentMovies: (limit = 12) =>
    request<Movie[]>(`/recent/movies?limit=${limit}`),

  getShowPreferences: (showId: string) =>
    request<ShowPreferencesResponse>(`/shows/${showId}/preferences`),

  setShowPreferences: (showId: string, prefs: ShowPreferences) =>
    request<ShowPreferencesResponse>(`/shows/${showId}/preferences`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(prefs),
    }),

  setAudio: (partId: string, streamId: string) =>
    request<{ status: string }>(`/settings/audio/${partId}?stream_id=${streamId}`, {
      method: 'PUT',
    }),

  setSubtitle: (partId: string, streamId: string) =>
    request<{ status: string }>(`/settings/subtitle/${partId}?stream_id=${streamId}`, {
      method: 'PUT',
    }),
}

import { useLayoutEffect, useRef, useState } from 'react'
import SearchPage from '@/pages/SearchPage'
import EpisodesPage from '@/pages/EpisodesPage'
import MoviePage from '@/pages/MoviePage'
import type { Show, Movie } from '@/types'

type View =
  | { type: 'search' }
  | { type: 'episodes'; show: Show }
  | { type: 'movie'; movie: Movie }

export default function App() {
  const [view, setView] = useState<View>({ type: 'search' })
  const searchScroll = useRef(0)

  // The search page stays mounted (just hidden) while a show or movie is open, so
  // Back returns to the same tab, search text and scroll position.
  const open = (next: View) => {
    searchScroll.current = window.scrollY
    setView(next)
  }
  const back = () => setView({ type: 'search' })

  useLayoutEffect(() => {
    window.scrollTo(0, view.type === 'search' ? searchScroll.current : 0)
  }, [view])

  return (
    <>
      <div hidden={view.type !== 'search'}>
        <SearchPage
          onSelectShow={(show) => open({ type: 'episodes', show })}
          onSelectMovie={(movie) => open({ type: 'movie', movie })}
        />
      </div>

      {view.type === 'episodes' && <EpisodesPage show={view.show} onBack={back} />}

      {view.type === 'movie' && <MoviePage movie={view.movie} onBack={back} />}
    </>
  )
}

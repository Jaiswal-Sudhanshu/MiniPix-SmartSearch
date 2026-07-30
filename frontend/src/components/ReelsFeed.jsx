import React from "react";

/**
 * Full-screen, snap-scrolling vertical feed - mirrors the real MiniPIX app's
 * short-video/reels format (swipe up between titles). Shown on mobile and
 * tablet viewports; desktop uses the grid catalog in MoviesPage instead.
 */
export default function ReelsFeed({ movies }) {
  return (
    <div className="h-[calc(100vh-64px)] overflow-y-scroll snap-y snap-mandatory scroll-smooth">
      {movies.map((movie) => (
        <div
          key={movie.external_id}
          className="h-[calc(100vh-64px)] snap-start relative flex items-end bg-gradient-to-t from-neutral-950 via-neutral-950/70 to-brand/30"
        >
          <div className="absolute top-4 left-4 right-4 flex justify-between items-center">
            <span className="text-xs text-white/80 bg-black/40 px-2 py-1 rounded-full">
              {movie.language} • {movie.release_year}
            </span>
            <span className="text-xs text-white/80 bg-black/40 px-2 py-1 rounded-full">⭐ {movie.rating}</span>
          </div>

          <div className="absolute right-3 bottom-28 flex flex-col items-center gap-5 text-white">
            <button className="flex flex-col items-center gap-1">
              <span className="text-2xl">♥</span>
              <span className="text-[10px]">Like</span>
            </button>
            <button className="flex flex-col items-center gap-1">
              <span className="text-2xl">💬</span>
              <span className="text-[10px]">Ask AI</span>
            </button>
            <button className="flex flex-col items-center gap-1">
              <span className="text-2xl">↗</span>
              <span className="text-[10px]">Share</span>
            </button>
          </div>

          <div className="p-5 pb-10 pr-16">
            <h2 className="text-lg font-semibold text-white">{movie.title}</h2>
            <div className="flex flex-wrap gap-1 my-2">
              {movie.genres.map((g) => (
                <span key={g} className="text-[10px] bg-brand/20 text-brand-light px-2 py-0.5 rounded-full">
                  {g}
                </span>
              ))}
            </div>
            <p className="text-xs text-neutral-300 line-clamp-2">{movie.description}</p>
          </div>
        </div>
      ))}
    </div>
  );
}

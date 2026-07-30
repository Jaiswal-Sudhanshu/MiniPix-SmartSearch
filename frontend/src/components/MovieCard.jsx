import React from "react";

export default function MovieCard({ movie }) {
  return (
    <div className="bg-neutral-900 rounded-xl p-4 border border-neutral-800 hover:border-brand transition">
      <h3 className="font-semibold text-lg">{movie.title}</h3>
      <p className="text-xs text-neutral-400 mt-1">
        {movie.language} • {movie.release_year} • ⭐ {movie.rating}
      </p>
      <div className="flex flex-wrap gap-1 mt-2">
        {movie.genres.map((g) => (
          <span key={g} className="text-xs bg-neutral-800 px-2 py-0.5 rounded-full text-neutral-300">
            {g}
          </span>
        ))}
      </div>
      <p className="text-sm text-neutral-300 mt-3 line-clamp-3">{movie.description}</p>
    </div>
  );
}

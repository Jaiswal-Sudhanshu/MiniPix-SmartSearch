import React, { useEffect, useState } from "react";
import MovieCard from "../components/MovieCard.jsx";
import ReelsFeed from "../components/ReelsFeed.jsx";
import { moviesApi } from "../api/endpoints";

export default function MoviesPage() {
  const [movies, setMovies] = useState([]);
  const [genre, setGenre] = useState("");
  const [language, setLanguage] = useState("");
  const [loading, setLoading] = useState(true);

  const fetchMovies = async () => {
    setLoading(true);
    try {
      const { data } = await moviesApi.list({
        page: 1,
        page_size: 24,
        genre: genre || undefined,
        language: language || undefined,
      });
      setMovies(data.items);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchMovies();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  if (loading) {
    return <p className="text-neutral-500 text-sm py-6 max-w-6xl mx-auto">Loading movies…</p>;
  }

  return (
    <>
      {/* Phone and tablet: full-screen vertical reels feed, matching the real MiniPIX app format */}
      <div className="lg:hidden -mx-6">
        <ReelsFeed movies={movies} />
      </div>

      {/* Desktop (lg and up): traditional filterable grid catalog */}
      <div className="hidden lg:block max-w-6xl mx-auto py-6">
        <h1 className="text-xl font-bold mb-4">Browse Movies</h1>

        <div className="flex gap-3 mb-6">
          <select
            value={genre}
            onChange={(e) => setGenre(e.target.value)}
            className="bg-neutral-900 border border-neutral-800 rounded px-3 py-2 text-sm"
          >
            <option value="">All genres</option>
            <option value="Comedy">Comedy</option>
            <option value="Thriller">Thriller</option>
            <option value="Drama">Drama</option>
            <option value="Romance">Romance</option>
            <option value="Action">Action</option>
          </select>
          <select
            value={language}
            onChange={(e) => setLanguage(e.target.value)}
            className="bg-neutral-900 border border-neutral-800 rounded px-3 py-2 text-sm"
          >
            <option value="">All languages</option>
            <option value="Bhojpuri">Bhojpuri</option>
            <option value="Hindi">Hindi</option>
            <option value="English">English</option>
          </select>
          <button
            onClick={fetchMovies}
            className="bg-brand hover:bg-brand-dark transition px-4 py-2 rounded text-sm"
          >
            Apply filters
          </button>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {movies.map((m) => (
            <MovieCard key={m.external_id} movie={m} />
          ))}
        </div>
      </div>
    </>
  );
}

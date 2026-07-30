import React from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext.jsx";
import Logo from "./Logo.jsx";

export default function NavBar() {
  const { isAuthenticated, logout } = useAuth();
  const navigate = useNavigate();

  return (
    <nav className="flex items-center justify-between px-6 py-4 bg-neutral-900 border-b border-neutral-800">
      <Link to="/" className="flex items-center gap-2">
        <Logo className="h-6 w-auto" />
        <span className="text-sm text-neutral-400 hidden sm:inline">SmartSearch</span>
      </Link>
      <div className="flex items-center gap-6 text-sm">
        <Link to="/movies" className="hover:text-brand transition">Movies</Link>
        <Link to="/chat" className="hover:text-brand transition">Ask SmartSearch</Link>
        <Link to="/faq" className="hover:text-brand transition">Help</Link>
        {isAuthenticated ? (
          <button
            onClick={() => {
              logout();
              navigate("/login");
            }}
            className="px-3 py-1.5 rounded bg-neutral-800 hover:bg-neutral-700 transition"
          >
            Log out
          </button>
        ) : (
          <Link to="/login" className="px-3 py-1.5 rounded bg-brand hover:bg-brand-dark transition">
            Log in
          </Link>
        )}
      </div>
    </nav>
  );
}

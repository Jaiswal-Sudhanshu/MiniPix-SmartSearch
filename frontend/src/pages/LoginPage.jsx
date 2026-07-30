import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext.jsx";
import Logo from "../components/Logo.jsx";

export default function LoginPage() {
  const [isRegisterMode, setIsRegisterMode] = useState(false);
  const [email, setEmail] = useState("");
  const [fullName, setFullName] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const { login, register } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      if (isRegisterMode) {
        await register(email, fullName, password);
      } else {
        await login(email, password);
      }
      navigate("/chat");
    } catch (err) {
      setError(err.response?.data?.error?.message || "Something went wrong. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex items-center justify-center min-h-[80vh]">
      <form onSubmit={handleSubmit} className="w-full max-w-sm bg-neutral-900 p-8 rounded-xl border border-neutral-800">
        <Logo className="h-8 w-auto mb-5" />
        <h1 className="text-2xl font-bold mb-1">{isRegisterMode ? "Create account" : "Welcome back"}</h1>
        <p className="text-sm text-neutral-400 mb-6">Sign in to ask MiniPIX SmartSearch anything.</p>

        {error && <div className="bg-red-900/40 text-red-300 text-sm rounded p-2 mb-4">{error}</div>}

        {isRegisterMode && (
          <input
            className="w-full mb-3 px-3 py-2 rounded bg-neutral-800 border border-neutral-700 text-sm"
            placeholder="Full name"
            value={fullName}
            onChange={(e) => setFullName(e.target.value)}
            required
          />
        )}
        <input
          type="email"
          className="w-full mb-3 px-3 py-2 rounded bg-neutral-800 border border-neutral-700 text-sm"
          placeholder="Email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          required
        />
        <input
          type="password"
          className="w-full mb-4 px-3 py-2 rounded bg-neutral-800 border border-neutral-700 text-sm"
          placeholder="Password (min 8 characters)"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          minLength={8}
          required
        />

        <button
          type="submit"
          disabled={loading}
          className="w-full bg-brand hover:bg-brand-dark transition rounded py-2 font-medium disabled:opacity-50"
        >
          {loading ? "Please wait..." : isRegisterMode ? "Create account" : "Log in"}
        </button>

        <button
          type="button"
          onClick={() => setIsRegisterMode(!isRegisterMode)}
          className="w-full text-xs text-neutral-400 mt-4 hover:text-white transition"
        >
          {isRegisterMode ? "Already have an account? Log in" : "New here? Create an account"}
        </button>
      </form>
    </div>
  );
}

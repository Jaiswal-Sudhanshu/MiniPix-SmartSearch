import React from "react";
import { Navigate, Route, Routes } from "react-router-dom";
import NavBar from "./components/NavBar.jsx";
import { useAuth } from "./context/AuthContext.jsx";
import ChatPage from "./pages/ChatPage.jsx";
import FaqPage from "./pages/FaqPage.jsx";
import LoginPage from "./pages/LoginPage.jsx";
import MoviesPage from "./pages/MoviesPage.jsx";

function RequireAuth({ children }) {
  const { isAuthenticated } = useAuth();
  return isAuthenticated ? children : <Navigate to="/login" replace />;
}

export default function App() {
  return (
    <div className="min-h-screen">
      <NavBar />
      <main className="px-6">
        <Routes>
          <Route path="/" element={<Navigate to="/chat" replace />} />
          <Route path="/login" element={<LoginPage />} />
          <Route path="/movies" element={<MoviesPage />} />
          <Route path="/faq" element={<FaqPage />} />
          <Route
            path="/chat"
            element={
              <RequireAuth>
                <ChatPage />
              </RequireAuth>
            }
          />
        </Routes>
      </main>
    </div>
  );
}

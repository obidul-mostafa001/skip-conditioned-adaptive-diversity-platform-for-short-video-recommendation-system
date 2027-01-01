import React from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import { Activity, Compass, Home, LogOut, User } from "lucide-react";
import { useAuth } from "../context/AuthContext";

export default function Navbar() {
  const { user, logout } = useAuth();
  const location = useLocation();
  const navigate = useNavigate();

  const navClass = (path) =>
    `flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-sm font-medium transition ${
      location.pathname === path
        ? "bg-blue-600 text-white"
        : "text-slate-300 hover:bg-slate-800 hover:text-white"
    }`;

  return (
    <header className="sticky top-0 z-40 border-b border-slate-800 bg-slate-950/90 backdrop-blur">
      <div className="mx-auto flex max-w-7xl items-center justify-between px-4 py-3">
        <Link to="/" className="flex items-center gap-2">
          <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-blue-600 font-bold text-white">
            AD
          </div>
          <div className="leading-tight">
            <div className="text-sm font-semibold text-white">Adaptive Diversity RecSys</div>
            <div className="text-[11px] text-slate-400">Skip-Conditioned Research Platform</div>
          </div>
        </Link>

        <nav className="flex items-center gap-1 sm:gap-2">
          <Link to="/" className={navClass("/")}>
            <Home className="h-4 w-4" />
            <span className="hidden sm:inline">Home</span>
          </Link>
          <Link to="/catalog" className={navClass("/catalog")}>Catalog</Link>
          <Link to="/feed" className={navClass("/feed")}>
            <Compass className="h-4 w-4" />
            <span>Feed</span>
          </Link>
          <Link to="/research" className={navClass("/research")}>
            <Activity className="h-4 w-4" />
            <span>Research Dashboard</span>
          </Link>

          {user ? (
            <>
              <Link to="/profile" className={navClass("/profile")}>
                <User className="h-4 w-4" />
                <span className="hidden sm:inline">{user.username}</span>
              </Link>
              <button
                onClick={() => {
                  logout();
                  navigate("/");
                }}
                className="flex items-center gap-1 rounded-lg px-2.5 py-1.5 text-sm text-slate-400 hover:bg-slate-800 hover:text-red-400"
                title="Logout"
              >
                <LogOut className="h-4 w-4" />
              </button>
            </>
          ) : (
            <Link
              to="/login"
              className="rounded-lg bg-blue-600 px-3 py-1.5 text-sm font-medium text-white hover:bg-blue-500"
            >
              Sign In
            </Link>
          )}
        </nav>
      </div>
    </header>
  );
}

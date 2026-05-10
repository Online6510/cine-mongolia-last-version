import { Link, NavLink, useNavigate } from "react-router-dom";
import { Film, Crown, LogOut, User, Shield, Menu, X, Home, Heart } from "lucide-react";
import { useAuth } from "../contexts/AuthContext";
import { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import SearchBar from "./SearchBar";

export default function Navbar() {
  const { user, logout } = useAuth();
  const nav = useNavigate();
  const [open, setOpen] = useState(false);

  const linkCls = ({ isActive }) =>
    `px-3 py-2 text-sm tracking-wide transition-colors ${isActive ? "text-white" : "text-white/60 hover:text-white"}`;

  return (
    <>
      <header className="fixed top-0 inset-x-0 z-50 glass-strong">
        <div className="max-w-7xl mx-auto px-4 md:px-8 h-16 flex items-center justify-between gap-4">
          <Link to="/" className="flex items-center gap-2 group" data-testid="brand-logo">
            <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-[#E50914] to-[#8C30F5] grid place-items-center shadow-lg group-hover:shadow-[0_0_30px_-5px_rgba(229,9,20,0.8)] transition-shadow">
              <Film className="w-4 h-4 text-white" />
            </div>
            <span className="font-display text-xl tracking-[0.04em]">CINE<span className="text-[#E50914]">.</span>MN</span>
          </Link>

          <nav className="hidden md:flex items-center gap-1">
            <NavLink to="/" end className={linkCls} data-testid="nav-home">Нүүр</NavLink>
            <NavLink to="/movies" className={linkCls} data-testid="nav-movies">Кино</NavLink>
            <NavLink to="/movies?type=series" className={linkCls} data-testid="nav-series">Цуврал</NavLink>
            <NavLink to="/subscription" className={linkCls} data-testid="nav-subscription">Premium эрх</NavLink>
            {user && <NavLink to="/watchlist" className={linkCls} data-testid="nav-watchlist">Миний жагсаалт</NavLink>}
            {user?.role === "admin" && <NavLink to="/admin" className={linkCls} data-testid="nav-admin">Админ самбар</NavLink>}
          </nav>

          <div className="hidden md:block">
            <SearchBar />
          </div>

          <div className="hidden md:flex items-center gap-2">
            {user ? (
              <div className="flex items-center gap-2">
                {user.is_premium && (
                  <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-xs bg-[#D4AF37]/15 text-[#F7D87A] border border-[#D4AF37]/30" data-testid="premium-badge">
                    <Crown className="w-3 h-3" /> Premium
                  </span>
                )}
                <span className="text-sm text-white/70 hidden lg:inline">{user.name}</span>
                <button onClick={() => { logout(); nav("/"); }} className="btn-ghost !py-1.5 !px-3" data-testid="logout-btn">
                  <LogOut className="w-4 h-4" />
                </button>
              </div>
            ) : (
              <>
                <Link to="/login" className="btn-ghost !py-2 !px-4" data-testid="login-link">Нэвтрэх</Link>
                <Link to="/register" className="btn-neon !py-2 !px-4" data-testid="register-link">Бүртгүүлэх</Link>
              </>
            )}
          </div>

          <button onClick={() => setOpen(true)} className="md:hidden p-2" data-testid="mobile-menu-btn"><Menu className="w-6 h-6" /></button>
        </div>
      </header>

      {/* Mobile slide menu */}
      <AnimatePresence>
        {open && (
          <motion.div
            initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}
            className="fixed inset-0 z-[60] md:hidden glass-strong"
          >
            <div className="p-6 flex items-center justify-between">
              <span className="font-display text-xl tracking-[0.04em]">CINE.MN</span>
              <button onClick={() => setOpen(false)} className="p-2"><X className="w-6 h-6" /></button>
            </div>
            <div className="px-6 mb-6">
              <SearchBar mobile onNavigate={() => setOpen(false)} />
            </div>
            <div className="flex flex-col px-6 gap-1">
              {[
                ["/", "Нүүр", Home, "m-home"],
                ["/movies", "Кино", Film, "m-movies"],
                ["/movies?type=series", "Цуврал", Film, "m-series"],
                ["/subscription", "Premium эрх", Crown, "m-sub"],
                ...(user ? [["/watchlist", "Миний жагсаалт", Heart, "m-wl"]] : []),
                ...(user?.role === "admin" ? [["/admin", "Админ самбар", Shield, "m-admin"]] : []),
              ].map(([to, label, Ic, tid]) => (
                <Link key={to} to={to} onClick={() => setOpen(false)} className="flex items-center gap-3 py-3 px-2 text-lg hover:text-[#E50914]" data-testid={tid}>
                  <Ic className="w-5 h-5" /> {label}
                </Link>
              ))}
              <div className="mt-6 grid gap-3">
                {user ? (
                  <>
                    <div className="text-white/60 text-sm flex items-center gap-2"><User className="w-4 h-4" /> {user.name}</div>
                    <button onClick={() => { logout(); setOpen(false); nav("/"); }} className="btn-ghost" data-testid="m-logout">Гарах</button>
                  </>
                ) : (
                  <>
                    <Link to="/login" onClick={() => setOpen(false)} className="btn-ghost text-center" data-testid="m-login">Нэвтрэх</Link>
                    <Link to="/register" onClick={() => setOpen(false)} className="btn-neon text-center" data-testid="m-register">Бүртгүүлэх</Link>
                  </>
                )}
              </div>
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      <div className="h-16" />
    </>
  );
}

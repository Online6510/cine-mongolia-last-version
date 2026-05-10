import { NavLink } from "react-router-dom";
import { Home, Film, Search, Heart, User } from "lucide-react";
import { useAuth } from "../contexts/AuthContext";

export default function MobileBottomNav() {
  const { user } = useAuth();
  const items = [
    { to: "/", icon: Home, label: "Нүүр", end: true, tid: "bn-home" },
    { to: "/movies", icon: Film, label: "Кино", tid: "bn-movies" },
    { to: "/search", icon: Search, label: "Хайх", tid: "bn-search" },
    { to: user ? "/watchlist" : "/login", icon: Heart, label: "Жагсаалт", tid: "bn-wl" },
    { to: user ? "/account" : "/login", icon: User, label: user ? "Хувийн" : "Нэвтрэх", tid: "bn-acct" },
  ];
  return (
    <nav className="md:hidden fixed bottom-0 inset-x-0 z-40 glass-strong border-t border-white/10" data-testid="mobile-bottom-nav">
      <div className="grid grid-cols-5 h-16">
        {items.map(({ to, icon: Ic, label, end, tid }) => (
          <NavLink
            key={tid}
            to={to}
            end={end}
            data-testid={tid}
            className={({ isActive }) => `flex flex-col items-center justify-center gap-0.5 text-[10px] tracking-wide transition-colors ${isActive ? "text-white" : "text-white/55"}`}
          >
            <Ic className="w-5 h-5" />
            {label}
          </NavLink>
        ))}
      </div>
      <div className="h-[env(safe-area-inset-bottom,0px)]" />
    </nav>
  );
}

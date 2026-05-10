import { useState, useEffect, useRef } from "react";
import { Search, X, Crown } from "lucide-react";
import { useNavigate, Link } from "react-router-dom";
import api from "../lib/api";
import { motion, AnimatePresence } from "framer-motion";

export default function SearchBar({ mobile = false, onNavigate }) {
  const [q, setQ] = useState("");
  const [open, setOpen] = useState(false);
  const [items, setItems] = useState([]);
  const debRef = useRef(null);
  const wrapRef = useRef(null);
  const nav = useNavigate();

  useEffect(() => {
    if (debRef.current) clearTimeout(debRef.current);
    if (!q.trim()) { setItems([]); return; }
    debRef.current = setTimeout(async () => {
      try {
        const { data } = await api.get(`/search/suggest?q=${encodeURIComponent(q.trim())}&limit=6`);
        setItems(data || []);
      } catch { setItems([]); }
    }, 220);
    return () => clearTimeout(debRef.current);
  }, [q]);

  useEffect(() => {
    const onClick = (e) => { if (wrapRef.current && !wrapRef.current.contains(e.target)) setOpen(false); };
    document.addEventListener("mousedown", onClick);
    return () => document.removeEventListener("mousedown", onClick);
  }, []);

  const submit = (e) => {
    e.preventDefault();
    if (q.trim()) {
      nav(`/movies?q=${encodeURIComponent(q.trim())}`);
      setOpen(false); onNavigate?.();
    }
  };

  return (
    <div ref={wrapRef} className={`relative ${mobile ? "w-full" : "w-64"}`}>
      <form onSubmit={submit} className="flex items-center gap-2 glass rounded-full px-4 py-1.5">
        <Search className="w-4 h-4 text-white/60 flex-shrink-0" />
        <input
          value={q}
          onFocus={() => setOpen(true)}
          onChange={(e) => { setQ(e.target.value); setOpen(true); }}
          placeholder="Хайх..."
          className="bg-transparent border-0 outline-none text-sm w-full p-0"
          style={{ background: "transparent", border: 0, padding: 0, boxShadow: "none" }}
          data-testid={mobile ? "search-input-mobile" : "search-input"}
        />
        {q && (
          <button type="button" onClick={() => { setQ(""); setItems([]); }} className="text-white/40 hover:text-white">
            <X className="w-3.5 h-3.5" />
          </button>
        )}
      </form>
      <AnimatePresence>
        {open && q.trim() && items.length > 0 && (
          <motion.div
            initial={{ opacity: 0, y: -6 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -6 }}
            transition={{ duration: 0.15 }}
            className="absolute top-full mt-2 left-0 right-0 glass-strong rounded-xl overflow-hidden border border-white/10 z-50 shadow-2xl"
            data-testid="search-suggestions"
          >
            {items.map((m) => (
              <Link
                key={m.id}
                to={`/movies/${m.id}`}
                onClick={() => { setOpen(false); onNavigate?.(); }}
                className="flex items-center gap-3 p-2 hover:bg-white/5 transition-colors"
                data-testid={`suggest-${m.id}`}
              >
                <div className="w-12 h-7 rounded overflow-hidden bg-black flex-shrink-0">
                  <img src={m.backdrop_url || m.poster_url} alt="" className="w-full h-full object-cover" />
                </div>
                <div className="min-w-0 flex-1">
                  <div className="text-sm truncate">{m.title_mn || m.title}</div>
                  <div className="text-[10px] text-white/50">{m.year}</div>
                </div>
                {m.is_premium && <Crown className="w-3 h-3 text-[#D4AF37] flex-shrink-0" />}
              </Link>
            ))}
            <button
              type="button"
              onClick={submit}
              className="block w-full text-center py-2.5 text-xs text-white/60 hover:text-white border-t border-white/10"
              data-testid="search-see-all"
            >
              "{q}" — бүх илэрц харах →
            </button>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}

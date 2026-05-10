import { useEffect, useState, useCallback } from "react";
import { Link } from "react-router-dom";
import { Play, Info, Star, Crown } from "lucide-react";
import { motion, AnimatePresence } from "framer-motion";
import api from "../lib/api";

export default function NetflixHero({ movies = [] }) {
  const featured = movies.filter((m) => m.featured).length ? movies.filter((m) => m.featured) : movies.slice(0, 5);
  const [idx, setIdx] = useState(0);

  useEffect(() => {
    if (featured.length < 2) return;
    const t = setInterval(() => setIdx((i) => (i + 1) % featured.length), 9000);
    return () => clearInterval(t);
  }, [featured.length]);

  if (!featured.length) {
    return (
      <section className="relative min-h-[88vh] bg-[#070709]" data-testid="hero-empty">
        <div className="absolute inset-0" style={{ background: "radial-gradient(circle at 30% 30%, rgba(229,9,20,0.25), transparent 60%), radial-gradient(circle at 70% 70%, rgba(140,48,245,0.18), transparent 55%)" }} />
        <div className="relative max-w-7xl mx-auto px-6 md:px-12 pt-32">
          <h1 className="font-display text-5xl md:text-7xl tracking-tight">Удахгүй</h1>
        </div>
      </section>
    );
  }

  const m = featured[idx];

  return (
    <section className="relative min-h-[92vh] overflow-hidden" data-testid="netflix-hero">
      <AnimatePresence mode="wait">
        <motion.div
          key={m.id}
          initial={{ opacity: 0, scale: 1.05 }}
          animate={{ opacity: 1, scale: 1 }}
          exit={{ opacity: 0 }}
          transition={{ duration: 1.2, ease: "easeOut" }}
          className="absolute inset-0"
        >
          <img src={m.backdrop_url || m.poster_url} alt={m.title} className="w-full h-full object-cover" />
          <div className="absolute inset-0 bg-gradient-to-r from-[#030407] via-[#030407]/80 to-transparent" />
          <div className="absolute inset-0 bg-gradient-to-t from-[#030407] via-[#030407]/30 to-transparent" />
        </motion.div>
      </AnimatePresence>

      <div className="relative z-10 max-w-7xl mx-auto px-6 md:px-12 pt-28 md:pt-36 pb-24 min-h-[92vh] flex items-end">
        <AnimatePresence mode="wait">
          <motion.div
            key={m.id}
            initial={{ opacity: 0, y: 30 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -20 }}
            transition={{ duration: 0.8, delay: 0.2 }}
            className="max-w-2xl"
          >
            <div className="text-[11px] tracking-[0.32em] uppercase text-[#E50914] mb-3 font-semibold">N · ОНЦЛОХ</div>
            <h1 className="font-display text-5xl md:text-7xl leading-[0.95] tracking-tight drop-shadow-[0_4px_18px_rgba(0,0,0,0.7)]">
              {m.title_mn || m.title}
            </h1>
            <div className="flex flex-wrap items-center gap-3 mt-4 text-sm text-white/80">
              {m.rating > 0 && <span className="inline-flex items-center gap-1.5"><Star className="w-3.5 h-3.5 text-[#D4AF37] fill-[#D4AF37]" /> {m.rating.toFixed(1)}</span>}
              {m.year ? <span>{m.year}</span> : null}
              {m.duration ? <span>{m.duration}мин</span> : null}
              {m.is_premium && <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded text-[10px] uppercase tracking-wider bg-[#D4AF37]/20 border border-[#D4AF37]/40 text-[#F7D87A]"><Crown className="w-2.5 h-2.5" /> Premium</span>}
              <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded text-[10px] uppercase tracking-wider bg-white/10 border border-white/20">HD</span>
            </div>
            <p className="mt-5 text-base md:text-lg text-white/85 max-w-xl leading-relaxed line-clamp-3 drop-shadow-[0_2px_10px_rgba(0,0,0,0.7)]">
              {m.description}
            </p>
            <div className="mt-7 flex flex-wrap gap-3">
              <Link to={`/movies/${m.id}?play=1`} className="btn-play" data-testid="hero-play-btn">
                <Play className="w-5 h-5 fill-black" /> Үзэх
              </Link>
              <Link to={`/movies/${m.id}`} className="btn-info" data-testid="hero-info-btn">
                <Info className="w-5 h-5" /> Дэлгэрэнгүй
              </Link>
            </div>
          </motion.div>
        </AnimatePresence>

        {/* Dots */}
        {featured.length > 1 && (
          <div className="absolute right-8 bottom-32 hidden md:flex flex-col gap-2 z-20">
            {featured.map((_, i) => (
              <button
                key={i}
                onClick={() => setIdx(i)}
                className={`w-1 h-8 rounded-full transition-all ${i === idx ? "bg-white" : "bg-white/30 hover:bg-white/60"}`}
                data-testid={`hero-dot-${i}`}
              />
            ))}
          </div>
        )}
      </div>

      <div className="absolute bottom-0 inset-x-0 h-32 bg-gradient-to-t from-[#030407] to-transparent z-10 pointer-events-none" />
    </section>
  );
}

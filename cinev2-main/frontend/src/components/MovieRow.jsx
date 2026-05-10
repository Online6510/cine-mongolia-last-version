import { useRef, useState, useEffect } from "react";
import { Link } from "react-router-dom";
import { Play, Plus, ChevronRight, ChevronLeft, Crown, Star, Info } from "lucide-react";
import { motion, AnimatePresence } from "framer-motion";

function HoverCard({ movie, onMouseLeave }) {
  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.94 }}
      animate={{ opacity: 1, scale: 1 }}
      exit={{ opacity: 0, scale: 0.94 }}
      transition={{ duration: 0.18 }}
      onMouseLeave={onMouseLeave}
      className="absolute z-30 left-1/2 -translate-x-1/2 -top-2 w-[20rem] glass-strong rounded-xl overflow-hidden shadow-2xl border border-white/10"
      style={{ boxShadow: "0 30px 60px -10px rgba(0,0,0,0.8)" }}
    >
      <div className="relative aspect-video bg-black">
        <img src={movie.backdrop_url || movie.poster_url} alt="" className="w-full h-full object-cover" />
        <div className="absolute inset-0 bg-gradient-to-t from-black/80 to-transparent" />
        {movie.is_premium && (
          <div className="absolute top-2 right-2 inline-flex items-center gap-1 px-2 py-0.5 rounded text-[9px] uppercase tracking-wider bg-[#D4AF37]/25 border border-[#D4AF37]/50 text-[#F7D87A]">
            <Crown className="w-2.5 h-2.5" /> Premium
          </div>
        )}
      </div>
      <div className="p-4">
        <div className="flex items-center gap-2">
          <Link to={`/movies/${movie.id}?play=1`} className="w-9 h-9 rounded-full bg-white text-black grid place-items-center hover:scale-110 transition-transform" data-testid={`hover-play-${movie.id}`}>
            <Play className="w-4 h-4 fill-black" />
          </Link>
          <Link to={`/movies/${movie.id}`} className="w-9 h-9 rounded-full border border-white/40 grid place-items-center hover:border-white transition-colors" data-testid={`hover-info-${movie.id}`}>
            <Plus className="w-4 h-4" />
          </Link>
          <Link to={`/movies/${movie.id}`} className="ml-auto text-xs text-white/60">
            <Info className="w-4 h-4" />
          </Link>
        </div>
        <Link to={`/movies/${movie.id}`} className="block mt-3">
          <h4 className="font-display text-lg leading-tight">{movie.title_mn || movie.title}</h4>
        </Link>
        <div className="flex items-center gap-2.5 mt-1.5 text-[11px] text-white/70">
          {movie.rating > 0 && <span className="inline-flex items-center gap-0.5 text-[#D4AF37]"><Star className="w-2.5 h-2.5 fill-[#D4AF37]" /> {movie.rating.toFixed(1)}</span>}
          {movie.year ? <span>{movie.year}</span> : null}
          {movie.duration ? <span>{movie.duration}мин</span> : null}
          <span className="px-1.5 py-0.5 rounded border border-white/20 text-[9px] uppercase tracking-wider">HD</span>
        </div>
        <div className="flex flex-wrap gap-x-2 mt-2 text-[10px] text-white/55">
          {(movie.genres || []).slice(0, 3).map((g, i, arr) => (
            <span key={g}>
              {g}{i < arr.length - 1 && <span className="text-white/30 ml-2">·</span>}
            </span>
          ))}
        </div>
        <p className="mt-2 text-[11px] text-white/60 line-clamp-2">{movie.description}</p>
      </div>
    </motion.div>
  );
}

function NetflixCard({ movie, large = false }) {
  const [hover, setHover] = useState(false);
  const [showHover, setShowHover] = useState(false);
  const timerRef = useRef(null);

  const onEnter = () => {
    setHover(true);
    timerRef.current = setTimeout(() => setShowHover(true), 600);
  };
  const onLeave = () => {
    setHover(false);
    setShowHover(false);
    if (timerRef.current) clearTimeout(timerRef.current);
  };

  return (
    <div
      className={`relative flex-shrink-0 ${large ? "w-72 md:w-80" : "w-52 md:w-64"} snap-start`}
      onMouseEnter={onEnter}
      onMouseLeave={onLeave}
    >
      <Link to={`/movies/${movie.id}`} className="block group" data-testid={`row-card-${movie.id}`}>
        <div className={`relative aspect-video rounded-lg overflow-hidden bg-[#0A0D14] border border-white/5 transition-all duration-300 ${hover ? "scale-[1.04] z-10 shadow-2xl ring-1 ring-white/15" : ""}`}>
          <img src={movie.backdrop_url || movie.poster_url} alt={movie.title} loading="lazy" className="w-full h-full object-cover transition-transform duration-700 group-hover:scale-105" />
          <div className="absolute inset-0 bg-gradient-to-t from-black/85 via-black/10 to-transparent" />
          {movie.is_premium && (
            <div className="absolute top-2 right-2 inline-flex items-center gap-1 px-1.5 py-0.5 rounded text-[9px] uppercase tracking-wider bg-[#D4AF37]/25 border border-[#D4AF37]/50 text-[#F7D87A]">
              <Crown className="w-2.5 h-2.5" /> Premium
            </div>
          )}
          <div className="absolute bottom-0 inset-x-0 p-3">
            <h4 className="font-display text-base leading-tight tracking-wide line-clamp-1">{movie.title_mn || movie.title}</h4>
            <div className="flex items-center gap-2 mt-0.5 text-[10px] text-white/60">
              {movie.rating > 0 && <span className="inline-flex items-center gap-0.5 text-[#D4AF37]"><Star className="w-2.5 h-2.5 fill-[#D4AF37]" /> {movie.rating.toFixed(1)}</span>}
              {movie.year ? <span>{movie.year}</span> : null}
            </div>
          </div>
        </div>
      </Link>
      <AnimatePresence>{showHover && <HoverCard movie={movie} onMouseLeave={onLeave} />}</AnimatePresence>
    </div>
  );
}

export default function MovieRow({ title, subtitle, movies, large = false, viewAll }) {
  const scrollRef = useRef(null);
  const [canL, setCanL] = useState(false);
  const [canR, setCanR] = useState(true);

  const update = () => {
    const el = scrollRef.current;
    if (!el) return;
    setCanL(el.scrollLeft > 4);
    setCanR(el.scrollLeft + el.clientWidth < el.scrollWidth - 4);
  };
  useEffect(() => { update(); }, [movies]);

  const scroll = (dir) => {
    const el = scrollRef.current;
    if (!el) return;
    const w = el.clientWidth * 0.85;
    el.scrollBy({ left: dir * w, behavior: "smooth" });
    setTimeout(update, 350);
  };

  if (!movies?.length) return null;

  return (
    <section className="relative py-5 md:py-7" data-testid={`row-${title}`}>
      <div className="max-w-[100rem] mx-auto px-6 md:px-12">
        <div className="flex items-end justify-between mb-3">
          <div>
            {subtitle && <div className="text-[10px] tracking-[0.3em] uppercase text-[#E50914] mb-1">{subtitle}</div>}
            <h2 className="font-display text-2xl md:text-3xl tracking-tight">{title}</h2>
          </div>
          {viewAll && (
            <Link to={viewAll} className="text-xs text-white/55 hover:text-white inline-flex items-center gap-1">
              Бүгд <ChevronRight className="w-4 h-4" />
            </Link>
          )}
        </div>
        <div className="relative group">
          {canL && (
            <button onClick={() => scroll(-1)} className="hidden md:grid absolute left-0 top-0 bottom-0 z-20 w-12 place-items-center bg-gradient-to-r from-[#030407] to-transparent opacity-0 group-hover:opacity-100 transition-opacity" data-testid={`row-prev-${title}`}>
              <ChevronLeft className="w-6 h-6" />
            </button>
          )}
          <div
            ref={scrollRef}
            onScroll={update}
            className="flex gap-3 md:gap-4 overflow-x-auto no-scrollbar snap-x snap-mandatory pb-2 pt-4"
            style={{ scrollPaddingLeft: 0 }}
          >
            {movies.map((m) => <NetflixCard key={m.id} movie={m} large={large} />)}
          </div>
          {canR && (
            <button onClick={() => scroll(1)} className="hidden md:grid absolute right-0 top-0 bottom-0 z-20 w-12 place-items-center bg-gradient-to-l from-[#030407] to-transparent opacity-0 group-hover:opacity-100 transition-opacity" data-testid={`row-next-${title}`}>
              <ChevronRight className="w-6 h-6" />
            </button>
          )}
        </div>
      </div>
    </section>
  );
}

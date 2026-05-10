import { useEffect, useState } from "react";
import api from "../lib/api";
import { Link } from "react-router-dom";
import { Heart, Crown, Star, Play } from "lucide-react";
import { motion } from "framer-motion";

export default function WatchlistPage() {
  const [movies, setMovies] = useState(null);
  useEffect(() => { api.get("/watchlist").then(({ data }) => setMovies(data)).catch(() => setMovies([])); }, []);

  return (
    <div className="app-content max-w-[100rem] mx-auto px-6 md:px-12 py-12">
      <div className="text-[11px] tracking-[0.28em] uppercase text-[#E50914] mb-2">My List</div>
      <h1 className="font-display text-4xl md:text-6xl tracking-tight mb-2">Миний жагсаалт</h1>
      <p className="text-white/55 font-editorial italic">Дараа үзэхээр хадгалсан кинонууд</p>
      <div className="mt-10">
        {!movies ? (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
            {Array.from({ length: 8 }).map((_, i) => <div key={i} className="aspect-video skeleton rounded-lg" />)}
          </div>
        ) : movies.length === 0 ? (
          <div className="text-center py-20 glass-strong rounded-2xl">
            <Heart className="w-10 h-10 mx-auto text-[#E50914] mb-4" />
            <h3 className="font-display text-2xl">Жагсаалт хоосон</h3>
            <p className="mt-2 text-white/55 font-editorial italic">Кино рүү ороод "Жагсаалт" товчийг дарна уу</p>
            <Link to="/movies" className="btn-play mt-6 inline-flex" data-testid="wl-empty-cta"><Play className="w-4 h-4 fill-black" /> Кино үзэх</Link>
          </div>
        ) : (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4 md:gap-5">
            {movies.map((m, i) => (
              <motion.div key={m.id} initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.4, delay: i * 0.04 }}>
                <Link to={`/movies/${m.id}`} className="group block" data-testid={`wl-card-${m.id}`}>
                  <div className="relative aspect-video rounded-lg overflow-hidden bg-[#0A0D14] border border-white/5 transition-all duration-300 hover:scale-[1.04] hover:ring-1 hover:ring-white/15">
                    <img src={m.backdrop_url || m.poster_url} alt={m.title} className="w-full h-full object-cover transition-transform group-hover:scale-105" />
                    <div className="absolute inset-0 bg-gradient-to-t from-black/85 via-transparent to-transparent" />
                    {m.is_premium && (
                      <div className="absolute top-2 right-2 inline-flex items-center gap-1 px-1.5 py-0.5 rounded text-[9px] uppercase tracking-wider bg-[#D4AF37]/25 border border-[#D4AF37]/50 text-[#F7D87A]">
                        <Crown className="w-2.5 h-2.5" /> Premium
                      </div>
                    )}
                    <div className="absolute bottom-0 inset-x-0 p-3">
                      <h4 className="font-display text-base leading-tight line-clamp-1">{m.title_mn || m.title}</h4>
                      <div className="flex items-center gap-2 mt-0.5 text-[10px] text-white/60">
                        {m.rating > 0 && <span className="inline-flex items-center gap-0.5 text-[#D4AF37]"><Star className="w-2.5 h-2.5 fill-[#D4AF37]" /> {m.rating.toFixed(1)}</span>}
                        {m.year ? <span>{m.year}</span> : null}
                      </div>
                    </div>
                  </div>
                </Link>
              </motion.div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

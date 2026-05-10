import { useEffect, useMemo, useState } from "react";
import { useSearchParams, Link } from "react-router-dom";
import api from "../lib/api";
import { X, Film, Play, Crown, Star, SlidersHorizontal } from "lucide-react";
import { motion } from "framer-motion";
import { useAuth } from "../contexts/AuthContext";

const PRICE_FILTERS = [{ key: "all", label: "Бүгд" }, { key: "free", label: "Үнэгүй" }, { key: "premium", label: "Premium" }];
const SORTS = [
  ["newest", "Шинээр"], ["trending", "Тренд"], ["top_rated", "Өндөр үнэлгээ"], ["most_watched", "Их үзсэн"], ["recommended", "Санал болгох"], ["year", "Он"],
];

function GridCard({ m, i }) {
  return (
    <motion.div initial={{ opacity: 0, y: 16 }} whileInView={{ opacity: 1, y: 0 }} viewport={{ once: true, margin: "-50px" }} transition={{ duration: 0.35, delay: Math.min(i * 0.015, 0.25) }}>
      <Link to={`/movies/${m.id}`} className="group block" data-testid={`grid-card-${m.id}`}>
        <div className="relative aspect-video rounded-xl overflow-hidden bg-[#0A0D14] border border-white/5 transition-all duration-300 hover:scale-[1.025] hover:z-10 hover:shadow-2xl hover:ring-1 hover:ring-white/15">
          <img src={m.backdrop_url || m.poster_url} alt={m.title} loading="lazy" className="w-full h-full object-cover transition-transform duration-500 group-hover:scale-105" />
          <div className="absolute inset-0 bg-gradient-to-t from-black/90 via-black/10 to-transparent" />
          <div className="absolute top-2 left-2 flex gap-1.5">
            {m.quality && <span className="px-1.5 py-0.5 rounded bg-black/45 border border-white/20 text-[9px] uppercase tracking-wider">{m.quality}</span>}
            {m.age_rating && <span className="px-1.5 py-0.5 rounded bg-black/45 border border-white/20 text-[9px] uppercase tracking-wider">{m.age_rating}</span>}
          </div>
          {m.is_premium && <div className="absolute top-2 right-2 inline-flex items-center gap-1 px-1.5 py-0.5 rounded text-[9px] uppercase tracking-wider bg-[#D4AF37]/25 border border-[#D4AF37]/50 text-[#F7D87A]"><Crown className="w-2.5 h-2.5" /> Premium</div>}
          <div className="absolute inset-0 grid place-items-center opacity-0 group-hover:opacity-100 transition-opacity"><div className="w-14 h-14 rounded-full bg-white/15 backdrop-blur-md border border-white/30 grid place-items-center"><Play className="w-6 h-6 text-white fill-white" /></div></div>
          <div className="absolute bottom-0 inset-x-0 p-3">
            <h4 className="font-display text-base leading-tight tracking-wide line-clamp-1">{m.title_mn || m.title}</h4>
            <div className="flex items-center gap-2 mt-1 text-[10px] text-white/60">
              {m.rating > 0 && <span className="inline-flex items-center gap-0.5 text-[#D4AF37]"><Star className="w-2.5 h-2.5 fill-[#D4AF37]" /> {Number(m.rating).toFixed(1)}</span>}
              {m.year ? <span>{m.year}</span> : null}{m.duration ? <span>{m.duration}мин</span> : null}
            </div>
          </div>
        </div>
      </Link>
    </motion.div>
  );
}

function GridSkeleton({ count = 12 }) { return <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4 md:gap-5">{Array.from({ length: count }).map((_, i) => <div key={i} className="aspect-video rounded-lg skeleton" />)}</div>; }

export default function MoviesPage() {
  const [params, setParams] = useSearchParams();
  const { user } = useAuth();
  const q = params.get("q") || "";
  const [movies, setMovies] = useState(null);
  const [opts, setOpts] = useState({ genres: [], years: [], countries: [], languages: [], qualities: [] });
  const [filters, setFilters] = useState({
    genre: params.get("genre") || "", year: params.get("year") || "", country: params.get("country") || "", language: params.get("language") || "", type: params.get("type") || "",
    price: params.get("is_premium") === "true" ? "premium" : params.get("is_premium") === "false" ? "free" : "all",
    quality: params.get("quality") || "", rating_min: params.get("rating_min") || "", sort: params.get("sort") || "newest",
  });

  useEffect(() => { api.get("/movies/meta/options").then(({ data }) => setOpts(data)).catch(() => {}); }, []);

  useEffect(() => {
    const controller = new AbortController();
    setMovies(null);
    const qs = new URLSearchParams();
    if (q) qs.set("q", q);
    Object.entries(filters).forEach(([k, v]) => { if (v && v !== "all" && k !== "price") qs.set(k, v); });
    if (filters.price === "premium") qs.set("is_premium", "true");
    if (filters.price === "free") qs.set("is_premium", "false");
    qs.set("limit", "200");
    api.get(`/movies?${qs.toString()}`, { signal: controller.signal }).then(({ data }) => setMovies(data)).catch(() => setMovies([]));
    const next = new URLSearchParams(q ? { q } : {});
    [...qs.entries()].forEach(([k, v]) => { if (k !== "limit") next.set(k, v); });
    setParams(next, { replace: true });
    return () => controller.abort();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [q, filters]);

  const activeCount = useMemo(() => Object.entries(filters).filter(([, v]) => v && v !== "all" && v !== "newest").length, [filters]);
  const clearAll = () => { setFilters({ genre: "", year: "", country: "", language: "", type: "", price: "all", quality: "", rating_min: "", sort: "newest" }); setParams({}); };

  return (
    <div className="app-content max-w-[100rem] mx-auto px-6 md:px-12 py-10">
      <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }}>
        <div className="text-[11px] tracking-[0.28em] uppercase text-[#E50914] mb-2">Premium catalog</div>
        <h1 className="font-display text-4xl md:text-6xl tracking-tight">{q ? <>«<span className="text-gradient">{q}</span>» хайлт</> : "Бүх кино"}</h1>
        <p className="text-white/55 mt-3">Төрөл, жил, улс, хэл, чанар, premium эрхээр нарийвчилж хайна.</p>
      </motion.div>

      <div className="mt-8 glass-strong rounded-2xl p-5">
        <div className="flex items-center gap-2 mb-4 text-white/70"><SlidersHorizontal className="w-4 h-4" /> <span className="text-sm tracking-wide">Шүүлтүүр</span>{activeCount > 0 && <button onClick={clearAll} className="ml-auto text-xs inline-flex items-center gap-1 text-white/60 hover:text-white" data-testid="clear-filters"><X className="w-3 h-3" /> Цэвэрлэх</button>}</div>
        <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-5 xl:grid-cols-10 gap-3">
          <select value={filters.genre} onChange={(e) => setFilters(f => ({ ...f, genre: e.target.value }))}><option value="">Төрөл</option>{opts.genres.map(g => <option key={g} value={g}>{g}</option>)}</select>
          <select value={filters.year} onChange={(e) => setFilters(f => ({ ...f, year: e.target.value }))}><option value="">Жил</option>{opts.years.map(y => <option key={y} value={y}>{y}</option>)}</select>
          <select value={filters.country} onChange={(e) => setFilters(f => ({ ...f, country: e.target.value }))}><option value="">Улс</option>{opts.countries.map(c => <option key={c} value={c}>{c}</option>)}</select>
          <select value={filters.language} onChange={(e) => setFilters(f => ({ ...f, language: e.target.value }))}><option value="">Хэл</option>{opts.languages.map(l => <option key={l} value={l}>{l}</option>)}</select>
          <select value={filters.type} onChange={(e) => setFilters(f => ({ ...f, type: e.target.value }))}><option value="">Бүгд</option><option value="movie">Кино</option><option value="series">Цуврал</option></select>
          <select value={filters.price} onChange={(e) => setFilters(f => ({ ...f, price: e.target.value }))}>{PRICE_FILTERS.map(p => <option key={p.key} value={p.key}>{p.label}</option>)}</select>
          <select value={filters.quality} onChange={(e) => setFilters(f => ({ ...f, quality: e.target.value }))}><option value="">Чанар</option>{(opts.qualities || []).map(q => <option key={q} value={q}>{q}</option>)}</select>
          <select value={filters.rating_min} onChange={(e) => setFilters(f => ({ ...f, rating_min: e.target.value }))}><option value="">Үнэлгээ</option><option value="8">8+</option><option value="7">7+</option><option value="6">6+</option></select>
          <select className="col-span-2 xl:col-span-2" value={filters.sort} onChange={(e) => setFilters(f => ({ ...f, sort: e.target.value }))}>{SORTS.map(([k, label]) => <option key={k} value={k}>{label}</option>)}</select>
        </div>
      </div>

      <div className="mt-10">
        {!movies ? <GridSkeleton /> : movies.length === 0 ? (
          <div className="text-center py-20"><div className="mx-auto w-20 h-20 rounded-full glass grid place-items-center mb-6"><Film className="w-8 h-8 text-[#E50914]" /></div><h3 className="font-display text-2xl tracking-wide">Илэрц олдсонгүй</h3><p className="mt-2 text-white/55">Шүүлтүүрээ өөрчлөх эсвэл хайлтын үг солиод үзээрэй</p><div className="mt-6 flex justify-center gap-2">{user?.role === "admin" ? <Link to="/admin" className="btn-play"><Film className="w-4 h-4" /> Кино нэмэх</Link> : <button onClick={clearAll} className="btn-info">Шүүлтүүр цэвэрлэх</button>}</div></div>
        ) : <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4 md:gap-5">{movies.map((m, i) => <GridCard key={m.id} m={m} i={i} />)}</div>}
      </div>
    </div>
  );
}

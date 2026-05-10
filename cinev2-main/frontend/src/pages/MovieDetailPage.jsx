import { useEffect, useState } from "react";
import { useParams, Link, useNavigate, useSearchParams } from "react-router-dom";
import api, { formatApiError } from "../lib/api";
import { Play, Plus, Check, Crown, Star, Clock, Calendar, Globe, Lock, Send, X, Languages, ShieldAlert, UserRound, Edit3, Share2 } from "lucide-react";
import { motion, AnimatePresence } from "framer-motion";
import { useAuth } from "../contexts/AuthContext";
import MovieRow from "../components/MovieRow";
import Seo from "../components/Seo";

function isEmbed(url) { return /(youtube\.com\/embed|archive\.org\/embed|player\.vimeo)/i.test(url || ""); }

export default function MovieDetailPage() {
  const { id } = useParams();
  const [params] = useSearchParams();
  const nav = useNavigate();
  const { user } = useAuth();
  const [movie, setMovie] = useState(null);
  const [similar, setSimilar] = useState([]);
  const [reviews, setReviews] = useState([]);
  const [inWatchlist, setInWatchlist] = useState(false);
  const [showPlayer, setShowPlayer] = useState(false);
  const [videoUrl, setVideoUrl] = useState("");
  const [error, setError] = useState("");
  const [expanded, setExpanded] = useState(false);
  const [reviewForm, setReviewForm] = useState({ rating: 8, comment: "" });

  useEffect(() => {
    setShowPlayer(false); setVideoUrl(""); setError("");
    (async () => {
      try {
        const { data } = await api.get(`/movies/${id}`);
        setMovie(data);
        api.post(`/movies/${id}/view`).catch(() => {});
        const [sim, r] = await Promise.all([api.get(`/movies/${id}/similar?limit=12`), api.get(`/movies/${id}/reviews`)]);
        setSimilar(sim.data || []); setReviews(r.data || []);
      } catch { setMovie(false); }
      if (user) { try { const wl = await api.get("/watchlist"); setInWatchlist(wl.data.some((m) => m.id === id)); } catch {} } else setInWatchlist(false);
    })();
  }, [id, user]);

  const toggleWatchlist = async () => { if (!user) return nav("/login"); if (inWatchlist) { await api.delete(`/watchlist/${id}`); setInWatchlist(false); } else { await api.post(`/watchlist/${id}`); setInWatchlist(true); } };
  const watch = async () => { if (!user) return nav("/login"); try { const { data } = await api.get(`/movies/${id}/watch`); setVideoUrl(data.video_url || ""); setShowPlayer(true); setError(""); } catch (e) { setError(e.response?.status === 402 ? "Premium захиалга шаардлагатай" : (formatApiError(e.response?.data?.detail) || "Алдаа гарлаа")); } };
  useEffect(() => { if (movie && params.get("play") === "1" && user) watch(); /* eslint-disable-next-line */ }, [movie, params, user]);
  const submitReview = async (e) => { e.preventDefault(); if (!user) return nav("/login"); try { await api.post(`/movies/${id}/reviews`, reviewForm); const r = await api.get(`/movies/${id}/reviews`); setReviews(r.data); setReviewForm({ rating: 8, comment: "" }); } catch {} };
  const share = async () => { try { await navigator.share?.({ title: movie.title_mn || movie.title, url: window.location.href }); } catch {} };

  if (movie === null) return <div className="min-h-[60vh] grid place-items-center text-white/60">Ачаалж байна...</div>;
  if (movie === false) return <div className="min-h-[60vh] grid place-items-center">Кино олдсонгүй</div>;
  const desc = movie.full_description || movie.description || "";

  return (
    <div className="app-content">
      <Seo title={movie.seo_title || movie.title_mn || movie.title} description={movie.seo_description || movie.description} image={movie.opengraph_image || movie.backdrop_url || movie.poster_url} type="video.movie" />
      <div className="relative min-h-[82vh] overflow-hidden">
        <div className="absolute inset-0"><img src={movie.backdrop_url || movie.poster_url} alt="" className="w-full h-full object-cover" /><div className="absolute inset-0 bg-gradient-to-r from-[#030407] via-[#030407]/78 to-transparent" /><div className="absolute inset-0 bg-gradient-to-t from-[#030407] via-[#030407]/35 to-transparent" /></div>
        <div className="relative z-10 max-w-7xl mx-auto px-6 md:px-12 pt-24 pb-12 min-h-[82vh] flex items-end">
          <motion.div initial={{ opacity: 0, y: 28 }} animate={{ opacity: 1, y: 0 }} className="max-w-3xl">
            <div className="flex flex-wrap gap-2 mb-4">
              {movie.is_premium && <span className="inline-flex items-center gap-2 px-3 py-1.5 rounded-full bg-[#D4AF37]/15 border border-[#D4AF37]/40 text-[#F7D87A] text-[11px] tracking-[0.22em] uppercase"><Crown className="w-3 h-3" /> Premium</span>}
              {movie.release_status === "coming_soon" && <span className="inline-flex items-center px-3 py-1.5 rounded-full bg-white/10 border border-white/20 text-xs">Удахгүй</span>}
              {user?.role === "admin" && <Link to="/admin" className="inline-flex items-center gap-1 px-3 py-1.5 rounded-full bg-white/10 border border-white/20 text-xs"><Edit3 className="w-3 h-3" /> Admin edit</Link>}
            </div>
            <h1 className="font-display text-5xl md:text-7xl tracking-tight leading-[0.95] drop-shadow-[0_4px_18px_rgba(0,0,0,0.7)]">{movie.title_mn || movie.title}</h1>
            {movie.title_en && movie.title_en !== movie.title_mn && <div className="text-white/55 text-xl mt-2">{movie.title_en}</div>}
            <div className="flex flex-wrap items-center gap-4 mt-5 text-sm text-white/80">
              {movie.rating > 0 && <span className="inline-flex items-center gap-1.5 text-[#D4AF37]"><Star className="w-4 h-4 fill-[#D4AF37]" /> {Number(movie.rating).toFixed(1)}</span>}
              {movie.year ? <span className="inline-flex items-center gap-1.5"><Calendar className="w-4 h-4" /> {movie.year}</span> : null}
              {movie.duration ? <span className="inline-flex items-center gap-1.5"><Clock className="w-4 h-4" /> {movie.duration}мин</span> : null}
              {movie.country ? <span className="inline-flex items-center gap-1.5"><Globe className="w-4 h-4" /> {movie.country}</span> : null}
              {movie.language ? <span className="inline-flex items-center gap-1.5"><Languages className="w-4 h-4" /> {movie.language}</span> : null}
              <span className="px-2 py-0.5 rounded border border-white/30 text-[10px] uppercase tracking-wider">{movie.quality || "HD"}</span>
              <span className="px-2 py-0.5 rounded border border-white/30 text-[10px] uppercase tracking-wider">{movie.age_rating || "13+"}</span>
            </div>
            <div className="flex flex-wrap gap-2 mt-4">{(movie.genres || []).map(g => <Link to={`/movies?genre=${encodeURIComponent(g)}`} key={g} className="px-3 py-1 rounded-full glass text-xs tracking-wide hover:text-white">{g}</Link>)}</div>
            <p className={`mt-5 text-white/85 max-w-2xl leading-relaxed text-base md:text-lg drop-shadow-[0_2px_10px_rgba(0,0,0,0.7)] ${expanded ? "" : "line-clamp-4"}`}>{desc}</p>
            {desc.length > 280 && <button onClick={() => setExpanded(!expanded)} className="text-white/60 hover:text-white text-sm mt-2">{expanded ? "Хураах" : "Дэлгэрэнгүй"}</button>}
            <div className="mt-7 flex flex-wrap gap-3"><button onClick={watch} className="btn-play" data-testid="watch-btn">{movie.is_premium && !user?.is_premium && user?.role !== "admin" ? <Lock className="w-5 h-5" /> : <Play className="w-5 h-5 fill-black" />}Үзэх</button><button onClick={toggleWatchlist} className="btn-info">{inWatchlist ? <><Check className="w-5 h-5" /> Жагсаалтад</> : <><Plus className="w-5 h-5" /> Жагсаалт</>}</button><button onClick={share} className="btn-ghost"><Share2 className="w-5 h-5" /> Share</button></div>
            {error && <div className="mt-4 inline-flex items-center gap-2 text-sm text-[#ff8a8a] glass rounded-lg px-4 py-2"><Lock className="w-4 h-4" /> {error}<Link to="/subscription" className="underline ml-2">Premium авах</Link></div>}
          </motion.div>
        </div>
      </div>

      <AnimatePresence>{showPlayer && <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="fixed inset-0 z-[80] bg-black/95 grid place-items-center px-4 py-6" onClick={() => setShowPlayer(false)}><motion.div initial={{ scale: 0.95, y: 20 }} animate={{ scale: 1, y: 0 }} exit={{ scale: 0.95, y: 20 }} onClick={(e) => e.stopPropagation()} className="relative w-full max-w-6xl"><button onClick={() => setShowPlayer(false)} className="absolute -top-12 right-0 p-2 hover:bg-white/10 rounded-full"><X className="w-6 h-6" /></button><div className="rounded-xl overflow-hidden bg-black aspect-video shadow-2xl ring-1 ring-white/10">{videoUrl ? (isEmbed(videoUrl) ? <iframe src={videoUrl + (videoUrl.includes("?") ? "&" : "?") + "autoplay=1"} className="w-full h-full" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" allowFullScreen title={movie.title} /> : <video src={videoUrl} controls autoPlay className="w-full h-full" />) : <div className="grid place-items-center h-full text-white/55">Видео хараахан байршуулагдаагүй</div>}</div><div className="mt-4 text-center"><h3 className="font-display text-xl">{movie.title_mn || movie.title}</h3></div></motion.div></motion.div>}</AnimatePresence>

      <section className="max-w-7xl mx-auto px-6 md:px-12 py-12 grid lg:grid-cols-[1fr_360px] gap-8">
        <div className="glass-strong rounded-3xl p-6">
          <h2 className="font-display text-3xl mb-5">Киноны мэдээлэл</h2>
          <div className="grid md:grid-cols-2 gap-4 text-sm">
            <InfoRow icon={UserRound} label="Найруулагч" value={movie.director || "—"} />
            <InfoRow label="Зохиолч" value={(movie.writers || []).join(", ") || "—"} />
            <InfoRow label="Продакшн" value={movie.production_company || "—"} />
            <InfoRow label="Дуу" value={(movie.audio_languages || []).join(", ") || movie.language || "—"} />
            <InfoRow label="Хадмал" value={(movie.subtitle_languages || []).join(", ") || "—"} />
            <InfoRow label="Ангилал" value={movie.age_rating_explanation || movie.age_rating || "—"} />
          </div>
          {(movie.cast || []).length > 0 && <div className="mt-6"><h3 className="font-semibold mb-3">Дүрүүд</h3><div className="flex flex-wrap gap-2">{movie.cast.map(c => <span key={c} className="px-3 py-1 rounded-full bg-white/8 border border-white/10 text-sm">{c}</span>)}</div></div>}
        </div>
        <div className="glass-strong rounded-3xl p-6">
          <h2 className="font-display text-2xl mb-5 flex items-center gap-2"><ShieldAlert className="w-5 h-5 text-[#D4AF37]" /> Насны ангилал</h2>
          <p className="text-white/65 text-sm leading-relaxed">{movie.age_rating_explanation || "Админ насны ангиллын тайлбарыг оруулна."}</p>
          {movie.is_premium && !user?.is_premium && <Link to="/subscription" className="btn-gold w-full justify-center mt-6"><Crown className="w-4 h-4" /> Premium эрх авах</Link>}
        </div>
      </section>

      {similar.length > 0 && <MovieRow title="Үүнтэй төстэй кинонууд" subtitle="Similar movies" movies={similar} />}

      <section className="max-w-7xl mx-auto px-6 md:px-12 py-16 grid lg:grid-cols-[1fr_360px] gap-10">
        <div><h2 className="font-display text-3xl tracking-tight mb-6">Сэтгэгдэл</h2>{reviews.length === 0 && <div className="text-white/50">Эхний сэтгэгдлийг та үлдээгээрэй</div>}<div className="space-y-4">{reviews.map(r => <div key={r.id} className="glass rounded-2xl p-5"><div className="flex items-center justify-between"><div className="font-medium">{r.user_name}</div><div className="inline-flex items-center gap-1 text-[#D4AF37] text-sm"><Star className="w-3 h-3 fill-[#D4AF37]" /> {r.rating}/10</div></div><p className="text-white/70 mt-2">{r.comment || "—"}</p></div>)}</div></div>
        <form onSubmit={submitReview} className="glass-strong rounded-2xl p-6 h-fit"><h3 className="font-display text-2xl mb-4">Үнэлгээ өгөх</h3><label className="text-xs text-white/50">Оноо</label><input type="number" min="1" max="10" value={reviewForm.rating} onChange={(e) => setReviewForm(f => ({ ...f, rating: Number(e.target.value) }))} /><label className="text-xs text-white/50 mt-3 block">Сэтгэгдэл</label><textarea rows={4} value={reviewForm.comment} onChange={(e) => setReviewForm(f => ({ ...f, comment: e.target.value }))} placeholder="Таны сэтгэгдэл..." /><button className="btn-neon w-full mt-4"><Send className="w-4 h-4" /> Илгээх</button></form>
      </section>
    </div>
  );
}

function InfoRow({ label, value, icon: Icon }) { return <div className="rounded-2xl bg-white/[0.04] border border-white/8 p-4"><div className="text-white/45 text-xs flex items-center gap-1">{Icon && <Icon className="w-3 h-3" />} {label}</div><div className="mt-1 text-white/85">{value}</div></div>; }

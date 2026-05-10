import { useEffect, useState } from "react";
import api from "../lib/api";
import NetflixHero from "../components/NetflixHero";
import MovieRow from "../components/MovieRow";
import { Link } from "react-router-dom";
import { Crown, Film, ShieldCheck } from "lucide-react";
import { useAuth } from "../contexts/AuthContext";

function rowSkeleton(n = 6) {
  return <div className="max-w-[100rem] mx-auto px-6 md:px-12 py-4"><div className="h-6 w-40 skeleton rounded mb-3" /><div className="flex gap-4 overflow-hidden">{Array.from({ length: n }).map((_, i) => <div key={i} className="flex-shrink-0 w-52 md:w-64 aspect-video skeleton rounded-lg" />)}</div></div>;
}

export default function HomePage() {
  const { user } = useAuth();
  const [all, setAll] = useState(null);
  const [collections, setCollections] = useState(null);

  useEffect(() => {
    let mounted = true;
    Promise.allSettled([
      api.get("/movies?limit=200&sort=recommended"),
      api.get("/movies/collections?limit=14"),
    ]).then(([moviesRes, colRes]) => {
      if (!mounted) return;
      setAll(moviesRes.status === "fulfilled" ? moviesRes.value.data : []);
      setCollections(colRes.status === "fulfilled" ? colRes.value.data : null);
    });
    return () => { mounted = false; };
  }, [user]);

  const c = collections || {};

  return (
    <div className="app-content">
      <NetflixHero movies={all || []} />
      <div className="-mt-20 relative z-10 space-y-2 pb-20">
        {!all ? <>{rowSkeleton()}{rowSkeleton()}{rowSkeleton()}</> : all.length === 0 ? (
          <div className="max-w-3xl mx-auto px-6 py-20 text-center glass-strong rounded-2xl">
            <Film className="w-12 h-12 text-[#E50914] mx-auto mb-4" />
            <h2 className="font-display text-3xl">Кино нэмэгдээгүй байна</h2>
            <p className="text-white/55 mt-3">Админ кино оруулах хүртэл хүлээнэ үү.</p>
            {user?.role === "admin" && <Link to="/admin" className="btn-play mt-6 inline-flex"><Film className="w-4 h-4" /> Кино нэмэх</Link>}
          </div>
        ) : (
          <>
            {c.continue_watching?.length > 0 && <MovieRow title="Үргэлжлүүлэн үзэх" subtitle="Continue Watching" movies={c.continue_watching} large viewAll="/account" />}
            {c.recommended?.length > 0 && <MovieRow title="Танд санал болгох" subtitle="Recommended" movies={c.recommended} large />}
            {c.trending?.length > 0 && <MovieRow title="Тренд болж буй" subtitle="Trending now" movies={c.trending} large viewAll="/movies?sort=trending" />}
            {c.new_releases?.length > 0 && <MovieRow title="Шинээр нэмэгдсэн" subtitle="New releases" movies={c.new_releases} viewAll="/movies?sort=newest" />}
            {c.mongolian?.length > 0 && <MovieRow title="Монгол кино" subtitle="Mongolian cinema" movies={c.mongolian} viewAll="/movies?country=Mongolia" />}
            {c.premium?.length > 0 && <MovieRow title="Premium кино" subtitle="Premium" movies={c.premium} viewAll="/movies?is_premium=true" />}
            {c.family?.length > 0 && <MovieRow title="Гэр бүлээрээ үзэх" subtitle="Family friendly" movies={c.family} />}
            {c.classics?.length > 0 && <MovieRow title="Сонгодог бүтээлүүд" subtitle="Classics" movies={c.classics} viewAll="/movies?genre=Сонгодог" />}
            {c.weekend?.length > 0 && <MovieRow title="Амралтын өдөр үзэх" subtitle="Weekend picks" movies={c.weekend} />}
            {c.top_rated?.length > 0 && <MovieRow title="Өндөр үнэлгээтэй" subtitle="Top rated" movies={c.top_rated} viewAll="/movies?sort=top_rated" />}
            {c.coming_soon?.length > 0 && <MovieRow title="Удахгүй нэмэгдэх" subtitle="Coming soon" movies={c.coming_soon} />}

            {!user?.is_premium && (
              <section className="max-w-[100rem] mx-auto px-6 md:px-12 py-12">
                <div className="relative overflow-hidden rounded-2xl glass-strong p-8 md:p-12 grid md:grid-cols-2 gap-6 items-center">
                  <div className="absolute inset-0 opacity-50" style={{ background: "radial-gradient(ellipse at right, rgba(212,175,55,0.25), transparent 60%), radial-gradient(ellipse at left, rgba(229,9,20,0.18), transparent 60%)" }} />
                  <div className="relative">
                    <div className="text-[11px] tracking-[0.3em] uppercase text-[#D4AF37] mb-2 flex items-center gap-2"><ShieldCheck className="w-4 h-4" /> Production payment</div>
                    <h3 className="font-display text-3xl md:text-4xl tracking-tight">Бүх контентыг түгжээгүйгээр</h3>
                    <p className="text-white/65 mt-3">Stripe эсвэл админ баталгаажуулалттай manual төлбөрөөр Premium эрх идэвхжүүлнэ.</p>
                  </div>
                  <div className="relative flex md:justify-end"><Link to="/subscription" className="btn-gold"><Crown className="w-4 h-4" /> Premium авах</Link></div>
                </div>
              </section>
            )}
          </>
        )}
      </div>
      <footer className="border-t border-white/5 py-10 mt-10 text-center text-white/40 text-sm px-6">
        <div className="font-display tracking-[0.18em] mb-2">CINE.MN</div>
        © {new Date().getFullYear()} CINE MONGOLIA · Бүх эрх хуулиар хамгаалагдсан · Зөвхөн лицензтэй / public domain контент
      </footer>
    </div>
  );
}

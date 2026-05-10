import { useState } from "react";
import { useNavigate, Link } from "react-router-dom";
import { useAuth } from "../contexts/AuthContext";
import { formatApiError } from "../lib/api";
import { motion } from "framer-motion";
import { Film, Mail, Lock, User } from "lucide-react";

export default function AuthPage({ mode = "login" }) {
  const isLogin = mode === "login";
  const { login, register } = useAuth();
  const nav = useNavigate();
  const [form, setForm] = useState({ name: "", email: "", password: "" });
  const [err, setErr] = useState("");
  const [busy, setBusy] = useState(false);

  const submit = async (e) => {
    e.preventDefault(); setErr(""); setBusy(true);
    try {
      if (isLogin) await login(form.email, form.password);
      else await register(form.name, form.email, form.password);
      nav("/");
    } catch (e) {
      setErr(formatApiError(e.response?.data?.detail) || "Алдаа гарлаа");
    } finally { setBusy(false); }
  };

  return (
    <div className="app-content min-h-[calc(100vh-4rem)] grid place-items-center px-6 py-12 relative">
      <div className="absolute inset-0 -z-10" style={{ background: "radial-gradient(circle at 30% 30%, rgba(140,48,245,0.25), transparent 50%), radial-gradient(circle at 70% 70%, rgba(6,182,212,0.18), transparent 55%)" }} />
      <motion.div
        initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.6 }}
        className="w-full max-w-md gradient-border p-1"
      >
        <div className="bg-[#0A0D14] rounded-[1.2rem] p-8">
          <div className="flex items-center gap-2 mb-2">
            <div className="w-9 h-9 rounded-lg bg-gradient-to-br from-[#8C30F5] to-[#06B6D4] grid place-items-center"><Film className="w-4 h-4" /></div>
            <span className="font-display tracking-[0.18em]">CINE.MN</span>
          </div>
          <h1 className="font-display text-3xl mt-2">{isLogin ? "Тавтай морил" : "Бүртгүүлэх"}</h1>
          <p className="text-white/55 font-editorial italic mt-1">{isLogin ? "Кино үзэхэд нэвтэрнэ үү" : "Шинэ дансаар эхлээрэй"}</p>

          <form onSubmit={submit} className="mt-6 space-y-3">
            {!isLogin && (
              <label className="block">
                <span className="text-xs text-white/55 mb-1 block">Нэр</span>
                <div className="relative">
                  <User className="w-4 h-4 absolute left-3 top-1/2 -translate-y-1/2 text-white/40" />
                  <input required value={form.name} onChange={(e) => setForm((f) => ({ ...f, name: e.target.value }))} className="w-full pl-10" placeholder="Нэр" data-testid="auth-name" />
                </div>
              </label>
            )}
            <label className="block">
              <span className="text-xs text-white/55 mb-1 block">И-мэйл</span>
              <div className="relative">
                <Mail className="w-4 h-4 absolute left-3 top-1/2 -translate-y-1/2 text-white/40" />
                <input required type="email" value={form.email} onChange={(e) => setForm((f) => ({ ...f, email: e.target.value }))} className="w-full pl-10" placeholder="you@email.com" data-testid="auth-email" />
              </div>
            </label>
            <label className="block">
              <span className="text-xs text-white/55 mb-1 block">Нууц үг</span>
              <div className="relative">
                <Lock className="w-4 h-4 absolute left-3 top-1/2 -translate-y-1/2 text-white/40" />
                <input required type="password" minLength="6" value={form.password} onChange={(e) => setForm((f) => ({ ...f, password: e.target.value }))} className="w-full pl-10" placeholder="••••••••" data-testid="auth-password" />
              </div>
            </label>
            {err && <div className="text-sm text-[#ff8a8a]" data-testid="auth-error">{err}</div>}
            <button type="submit" disabled={busy} className="btn-neon w-full disabled:opacity-50" data-testid="auth-submit">
              {busy ? "Уншиж байна..." : isLogin ? "Нэвтрэх" : "Бүртгүүлэх"}
            </button>
          </form>

          <div className="mt-6 text-center text-white/55 text-sm">
            {isLogin ? "Шинэ хэрэглэгч үү?" : "Аль хэдийн бүртгэлтэй юу?"}{" "}
            <Link to={isLogin ? "/register" : "/login"} className="text-white underline" data-testid="auth-switch">
              {isLogin ? "Бүртгүүлэх" : "Нэвтрэх"}
            </Link>
          </div>
        </div>
      </motion.div>
    </div>
  );
}

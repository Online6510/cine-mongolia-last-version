import { useEffect, useState } from "react";
import api from "../lib/api";
import { useAuth } from "../contexts/AuthContext";
import { Crown, CreditCard, Clock, ShieldCheck } from "lucide-react";

function fmt(d) { return d ? new Date(d).toLocaleString() : "—"; }
function money(amount, currency = "mnt") { return String(currency).toLowerCase() === "mnt" ? `${Number(amount || 0).toLocaleString()}₮` : `${amount} ${String(currency).toUpperCase()}`; }

export default function AccountPage() {
  const { user, refresh } = useAuth();
  const [payments, setPayments] = useState([]);
  const [subs, setSubs] = useState([]);
  const [info, setInfo] = useState(null);

  useEffect(() => {
    refresh?.();
    api.get("/payments/me").then(({ data }) => setPayments(data || [])).catch(() => setPayments([]));
    api.get("/subscriptions/me").then(({ data }) => { setInfo(data); setSubs(data.subscriptions || []); }).catch(() => {});
  }, [refresh]);

  return (
    <div className="app-content max-w-6xl mx-auto px-6 md:px-12 py-12">
      <div className="glass-strong rounded-3xl p-8">
        <div className="text-[11px] tracking-[0.28em] uppercase text-[#D4AF37] mb-2">Account</div>
        <h1 className="font-display text-4xl md:text-6xl">Миний эрх</h1>
        <div className="grid md:grid-cols-3 gap-4 mt-8">
          <div className="glass rounded-2xl p-5"><div className="text-white/50 text-xs">Нэр</div><div className="font-semibold mt-1">{user?.name}</div></div>
          <div className="glass rounded-2xl p-5"><div className="text-white/50 text-xs">И-мэйл</div><div className="font-semibold mt-1 break-all">{user?.email}</div></div>
          <div className="glass rounded-2xl p-5"><div className="text-white/50 text-xs">Premium</div><div className="font-semibold mt-1 flex items-center gap-2">{user?.is_premium ? <><Crown className="w-4 h-4 text-[#D4AF37]" /> Идэвхтэй</> : "Идэвхгүй"}</div></div>
        </div>
        <div className="mt-4 text-white/60 flex items-center gap-2"><Clock className="w-4 h-4" /> Дуусах огноо: {fmt(info?.premium_expires_at || user?.premium_expires_at)}</div>
      </div>

      <section className="mt-10">
        <h2 className="font-display text-3xl mb-4 flex items-center gap-2"><CreditCard className="w-6 h-6" /> Төлбөрийн түүх</h2>
        <div className="glass rounded-2xl overflow-x-auto">
          <table className="w-full text-sm min-w-[720px]">
            <thead className="text-white/55 text-xs uppercase tracking-[0.18em]"><tr><th className="p-3 text-left">Order ID</th><th className="p-3 text-left">Багц</th><th className="p-3 text-left">Төлөв</th><th className="p-3 text-left">Дүн</th><th className="p-3 text-left">Screenshot</th><th className="p-3 text-left">Огноо</th></tr></thead>
            <tbody>{payments.map(p => <tr key={p.id || p.session_id} className="border-t border-white/5"><td className="p-3 font-mono">{p.order_id || p.payment_reference || p.session_id || "—"}</td><td className="p-3">{p.package_name || p.package_id}</td><td className="p-3"><span className="px-2 py-1 rounded-full bg-white/10">{p.payment_status}</span>{p.rejection_reason && <div className="text-red-200/70 text-xs mt-1">{p.rejection_reason}</div>}</td><td className="p-3">{money(p.amount, p.currency)}</td><td className="p-3">{p.screenshot_data_url ? <a href={p.screenshot_data_url} target="_blank" rel="noreferrer" className="underline text-white/70">харах</a> : "—"}</td><td className="p-3 text-white/60">{fmt(p.submitted_at || p.created_at)}</td></tr>)}</tbody>
          </table>
          {payments.length === 0 && <div className="p-6 text-center text-white/50">Төлбөрийн бүртгэл алга.</div>}
        </div>
      </section>

      <section className="mt-10">
        <h2 className="font-display text-3xl mb-4 flex items-center gap-2"><ShieldCheck className="w-6 h-6" /> Premium сунгалтууд</h2>
        <div className="grid md:grid-cols-2 gap-4">
          {subs.map(s => <div key={s.id} className="glass rounded-2xl p-5"><div className="font-semibold">{s.package_id}</div><div className="text-white/55 text-sm mt-1">{fmt(s.starts_at)} → {fmt(s.expires_at)}</div><div className="text-white/45 text-xs mt-2">source: {s.source || "stripe"}</div></div>)}
          {subs.length === 0 && <div className="text-white/50">Одоогоор subscription бүртгэл алга.</div>}
        </div>
      </section>
    </div>
  );
}

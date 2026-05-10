import { useEffect, useState } from "react";
import { useSearchParams, useNavigate } from "react-router-dom";
import api from "../lib/api";

export default function SubscriptionSuccessPage() {
  const [params] = useSearchParams();
  const nav = useNavigate();
  const sid = params.get("session_id");
  const [msg, setMsg] = useState("Төлбөрийг батлаж байна...");

  useEffect(() => {
    if (!sid) { nav("/"); return; }
    let attempts = 0;
    const tick = async () => {
      try {
        const { data } = await api.get(`/subscriptions/status/${sid}`);
        if (data.payment_status === "paid") { setMsg("Premium идэвхжлээ ✨"); setTimeout(() => nav("/"), 1500); return; }
        if (data.status === "expired") { setMsg("Хугацаа дууссан"); return; }
        attempts++;
        if (attempts < 8) setTimeout(tick, 2000);
        else setMsg("Төлбөр баталгаажуулж байна — удахгүй идэвхжих болно");
      } catch { attempts++; if (attempts < 8) setTimeout(tick, 2000); }
    };
    tick();
  }, [sid, nav]);

  return (
    <div className="min-h-[60vh] grid place-items-center text-center px-6">
      <div className="glass-strong rounded-3xl p-10 max-w-md">
        <div className="w-16 h-16 mx-auto rounded-full bg-gradient-to-br from-[#D4AF37] to-[#8C30F5] grid place-items-center mb-4 pulse-glow">✓</div>
        <h2 className="font-display text-3xl tracking-wide">{msg}</h2>
      </div>
    </div>
  );
}

import { useEffect, useMemo, useState } from "react";
import api, { formatApiError } from "../lib/api";
import { AlertTriangle, CheckCircle2, Copy, Crown, Landmark, Loader2, ShieldCheck, UploadCloud, XCircle } from "lucide-react";
import { motion } from "framer-motion";
import { useAuth } from "../contexts/AuthContext";
import { Link, useNavigate } from "react-router-dom";

function formatMoney(amount, currency = "mnt") {
  if (String(currency).toLowerCase() === "mnt") return `${Number(amount || 0).toLocaleString()}₮`;
  return `${amount} ${String(currency).toUpperCase()}`;
}

function statusText(status) {
  const map = {
    awaiting_screenshot: "Screenshot хүлээж байна",
    pending_review: "Админ шалгаж байна",
    paid: "Баталгаажсан",
    rejected: "Татгалзсан",
  };
  return map[status] || status || "—";
}

function fileToDataUrl(file) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => resolve(reader.result);
    reader.onerror = reject;
    reader.readAsDataURL(file);
  });
}

export default function SubscriptionPage() {
  const [config, setConfig] = useState(null);
  const [order, setOrder] = useState(null);
  const [bankInfo, setBankInfo] = useState(null);
  const [loading, setLoading] = useState(true);
  const [creating, setCreating] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [form, setForm] = useState({ payer_name: "", phone: "", note: "", screenshot_data_url: "" });
  const [screenshotName, setScreenshotName] = useState("");
  const { user } = useAuth();
  const nav = useNavigate();

  useEffect(() => {
    api.get("/subscriptions/config")
      .then(({ data }) => setConfig(data))
      .catch((e) => setError(formatApiError(e.response?.data?.detail)))
      .finally(() => setLoading(false));
  }, []);

  const premiumPackage = useMemo(() => {
    const packages = config?.packages || {};
    return packages.premium || Object.values(packages).find((p) => !p.hidden) || Object.values(packages)[0];
  }, [config]);

  const createOrder = async () => {
    if (!user) return nav("/login");
    setError(""); setMessage(""); setCreating(true);
    try {
      const { data } = await api.post("/subscriptions/manual-order", { package_id: "premium" });
      setOrder(data.transaction);
      setBankInfo(data.bank_info);
      setMessage(data.reused ? "Өмнөх Pending Order-г дахин харуулж байна." : "Order ID үүслээ. Одоо банкны шилжүүлгээ хийгээд screenshot оруулна уу.");
    } catch (e) {
      setError(formatApiError(e.response?.data?.detail));
    } finally {
      setCreating(false);
    }
  };

  useEffect(() => {
    if (!loading && user && config?.manual_payment_enabled && !order && !creating) createOrder();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [loading, user, config?.manual_payment_enabled]);

  const copy = async (value) => {
    try {
      await navigator.clipboard.writeText(value || "");
      setMessage("Хуулагдлаа");
    } catch (_) {
      setMessage("Copy хийх боломжгүй байна. Гараар хуулна уу.");
    }
  };

  const onFile = async (e) => {
    const file = e.target.files?.[0];
    setError("");
    if (!file) return;
    if (!file.type.startsWith("image/")) {
      setError("Screenshot зөвхөн зураг файл байх ёстой.");
      return;
    }
    if (file.size > 3 * 1024 * 1024) {
      setError("Screenshot 3MB-аас бага байх ёстой.");
      return;
    }
    const dataUrl = await fileToDataUrl(file);
    setForm((f) => ({ ...f, screenshot_data_url: dataUrl }));
    setScreenshotName(file.name);
  };

  const submitScreenshot = async (e) => {
    e.preventDefault();
    if (!user) return nav("/login");
    if (!order?.id) {
      setError("Эхлээд Order ID үүсгэнэ үү.");
      return;
    }
    if (!form.screenshot_data_url) {
      setError("Төлбөр төлсөн screenshot оруулна уу.");
      return;
    }
    setError(""); setMessage(""); setSubmitting(true);
    try {
      const { data } = await api.post(`/subscriptions/manual-order/${order.id}/screenshot`, form);
      setOrder(data.transaction);
      setMessage(data.message || "Screenshot илгээгдлээ. Админ шалгасны дараа эрх идэвхжинэ.");
      setForm({ payer_name: "", phone: "", note: "", screenshot_data_url: "" });
      setScreenshotName("");
    } catch (e2) {
      setError(formatApiError(e2.response?.data?.detail));
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="app-content max-w-6xl mx-auto px-6 md:px-12 py-14">
      <motion.div initial={{ opacity: 0, y: 18 }} animate={{ opacity: 1, y: 0 }} className="text-center max-w-3xl mx-auto">
        <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-[#D4AF37]/15 border border-[#D4AF37]/30 text-[#F7D87A] text-[11px] tracking-[0.25em] uppercase mb-4">
          <ShieldCheck className="w-3.5 h-3.5" /> MVP Bank Payment
        </div>
        <h1 className="font-display text-4xl md:text-7xl tracking-tight">CINE MONGOLIA — <span className="text-gradient">Төлбөр төлөх</span></h1>
        <p className="mt-5 text-white/65 text-lg">Bank transfer + Order ID + Screenshot upload + Admin approve. Fake success байхгүй.</p>
      </motion.div>

      {message && <div className="mt-8 glass-strong rounded-2xl p-4 text-center text-emerald-200" data-testid="payment-message">{message}</div>}
      {error && <div className="mt-8 glass-strong rounded-2xl p-4 text-center text-[#ff8a8a]" data-testid="payment-error">{error}</div>}

      {loading ? (
        <div className="mt-12 h-96 skeleton rounded-3xl" />
      ) : !user ? (
        <div className="mt-12 glass-strong rounded-3xl p-8 text-center">
          <Crown className="w-12 h-12 mx-auto text-[#D4AF37]" />
          <h2 className="font-display text-3xl mt-4">Premium авахын тулд нэвтэрнэ үү</h2>
          <button onClick={() => nav("/login")} className="btn-gold mt-6">Нэвтрэх</button>
        </div>
      ) : (
        <div className="mt-12 grid lg:grid-cols-[1.05fr_0.95fr] gap-6 items-start">
          <section className="glass-strong rounded-3xl overflow-hidden border border-white/10">
            <div className="p-6 md:p-8 bg-gradient-to-br from-[#111827] via-[#080B12] to-[#030407] border-b border-white/10">
              <div className="flex flex-wrap items-center justify-between gap-4">
                <div>
                  <div className="text-[11px] tracking-[0.26em] uppercase text-[#D4AF37]">Bank transfer details</div>
                  <h2 className="font-display text-3xl md:text-4xl mt-1">Premium төлбөр</h2>
                </div>
                <div className="px-3 py-1.5 rounded-full bg-white/10 border border-white/10 text-sm">{statusText(order?.payment_status)}</div>
              </div>
            </div>

            <div className="p-6 md:p-8 space-y-4">
              <div className="grid md:grid-cols-2 gap-4">
                <Info label="Багц" value={bankInfo?.package || premiumPackage?.name || "Premium"} />
                <Info label="Дүн" value={bankInfo?.amount_display || formatMoney(premiumPackage?.amount, premiumPackage?.currency)} highlight />
                <Info label="Төлөх банк" value={bankInfo?.bank_name || config?.manual_payment?.bank_name || "ХААН Банк"} />
                <Info label="Дансны дугаар" value={bankInfo?.account || config?.manual_payment?.account} copy={() => copy(bankInfo?.account || config?.manual_payment?.account)} />
                <Info label="Данс эзэмшигч" value={bankInfo?.account_name || config?.manual_payment?.account_name || "Э.Тэмүүлэн"} />
                <Info label="Order ID" value={bankInfo?.order_id || order?.order_id || "Үүсгэж байна..."} copy={() => copy(bankInfo?.order_id || order?.order_id)} highlight />
              </div>

              <div className="rounded-2xl bg-[#D4AF37]/10 border border-[#D4AF37]/30 p-5">
                <div className="text-white/55 text-sm mb-2">Гүйлгээний утга</div>
                <div className="flex flex-wrap items-center justify-between gap-3">
                  <div className="font-display text-3xl text-[#F7D87A] tracking-tight">{bankInfo?.transaction_value || order?.order_id || "CM-ORDER-1024"}</div>
                  <button onClick={() => copy(bankInfo?.transaction_value || order?.order_id)} className="btn-ghost !py-2 !px-3"><Copy className="w-4 h-4" /> Copy</button>
                </div>
              </div>

              <div className="rounded-2xl bg-[#E50914]/10 border border-[#E50914]/25 p-5">
                <div className="flex items-start gap-3">
                  <AlertTriangle className="w-5 h-5 text-[#ffb4b4] mt-0.5 flex-shrink-0" />
                  <div className="text-sm text-white/75 leading-relaxed space-y-1">
                    <p>Гүйлгээний утга дээр дээрх кодыг заавал бичнэ үү.</p>
                    <p>Төлбөр төлсний дараа screenshot оруулна уу.</p>
                    <p>Админ шалгасны дараа таны эрх идэвхжинэ.</p>
                  </div>
                </div>
              </div>

              <div className="rounded-2xl bg-white/[0.035] border border-white/10 p-5 text-sm text-white/55 leading-relaxed">
                <b className="text-white/80">Анхаарах зүйл:</b> Дансны дугаар тавихдаа картын дугаар, CVV, нууц үг, банкны аппын код огт тавьж болохгүй. Зөвхөн банкны нэр, дансны дугаар, данс эзэмшигч, төлөх дүн, гүйлгээний утга байхад хангалттай.
              </div>

              {!order && <button onClick={createOrder} disabled={creating} className="btn-gold w-full disabled:opacity-60"><Landmark className="w-4 h-4" /> {creating ? "Order үүсгэж байна..." : "Order ID үүсгэх"}</button>}
            </div>
          </section>

          <form onSubmit={submitScreenshot} className="glass-strong rounded-3xl p-6 md:p-8 grid gap-4" data-testid="manual-payment-form">
            <div>
              <div className="text-[11px] tracking-[0.25em] uppercase text-[#D4AF37] mb-2">Screenshot upload</div>
              <h3 className="font-display text-3xl">Төлбөр төлсөн, screenshot оруулах</h3>
              <p className="text-white/55 text-sm mt-2">Админ screenshot болон Order ID-г шалгаад Approve дарсны дараа Premium эрх идэвхжинэ.</p>
            </div>

            <input required placeholder="Төлөгчийн нэр" value={form.payer_name} onChange={(e) => setForm((f) => ({ ...f, payer_name: e.target.value }))} />
            <input placeholder="Утас" value={form.phone} onChange={(e) => setForm((f) => ({ ...f, phone: e.target.value }))} />

            <label className="group rounded-2xl border border-dashed border-white/20 bg-white/[0.035] hover:bg-white/[0.06] transition p-6 text-center cursor-pointer">
              <input type="file" accept="image/png,image/jpeg,image/jpg,image/webp" onChange={onFile} className="hidden" />
              <UploadCloud className="w-10 h-10 mx-auto text-[#D4AF37]" />
              <div className="font-semibold mt-3">Screenshot сонгох</div>
              <div className="text-sm text-white/45 mt-1">PNG, JPG, WebP · 3MB хүртэл</div>
              {screenshotName && <div className="text-emerald-200 text-sm mt-3">{screenshotName}</div>}
            </label>

            {form.screenshot_data_url && <img src={form.screenshot_data_url} alt="Payment screenshot preview" className="rounded-2xl border border-white/10 max-h-64 object-contain bg-black/30" />}
            <textarea placeholder="Нэмэлт тайлбар / банкны гүйлгээний мэдээлэл" value={form.note} onChange={(e) => setForm((f) => ({ ...f, note: e.target.value }))} rows={3} />

            <button disabled={submitting || !order?.id || order?.payment_status === "paid"} className="btn-gold w-full disabled:opacity-60">
              {submitting ? <Loader2 className="w-4 h-4 animate-spin" /> : <UploadCloud className="w-4 h-4" />}
              {submitting ? "Илгээж байна..." : "Төлбөр төлсөн, screenshot оруулах"}
            </button>

            {order?.payment_status === "pending_review" && <div className="flex gap-2 rounded-2xl bg-amber-400/10 border border-amber-400/25 p-4 text-amber-100 text-sm"><Loader2 className="w-4 h-4 animate-spin mt-0.5" /> Админ шалгаж байна. Баталгаажмагц Premium эрх идэвхжинэ.</div>}
            {order?.payment_status === "paid" && <div className="flex gap-2 rounded-2xl bg-emerald-400/10 border border-emerald-400/25 p-4 text-emerald-100 text-sm"><CheckCircle2 className="w-4 h-4 mt-0.5" /> Төлбөр баталгаажсан. Premium эрх идэвхтэй.</div>}
            {order?.payment_status === "rejected" && <div className="flex gap-2 rounded-2xl bg-red-400/10 border border-red-400/25 p-4 text-red-100 text-sm"><XCircle className="w-4 h-4 mt-0.5" /> Төлбөр татгалзсан. {order?.rejection_reason}</div>}

            <Link to="/account" className="text-sm text-white/45 hover:text-white underline text-center">Миний төлбөрийн түүх харах</Link>
          </form>
        </div>
      )}
    </div>
  );
}

function Info({ label, value, highlight, copy }) {
  return (
    <div className={`rounded-2xl p-4 border ${highlight ? "bg-[#D4AF37]/10 border-[#D4AF37]/25" : "bg-white/[0.035] border-white/10"}`}>
      <div className="text-white/45 text-xs mb-1">{label}</div>
      <div className="flex items-center justify-between gap-3">
        <div className={`font-semibold break-all ${highlight ? "text-[#F7D87A]" : "text-white/85"}`}>{value || "—"}</div>
        {copy && <button type="button" onClick={copy} className="p-2 rounded-lg hover:bg-white/10"><Copy className="w-4 h-4" /></button>}
      </div>
    </div>
  );
}

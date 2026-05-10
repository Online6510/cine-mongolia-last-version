export function MovieGridSkeleton({ count = 8 }) {
  return (
    <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-6 gap-4 md:gap-6">
      {Array.from({ length: count }).map((_, i) => (
        <div key={i} className="aspect-[2/3] rounded-2xl skeleton" />
      ))}
    </div>
  );
}

export function EmptyState({ title = "Хоосон байна", subtitle, action }) {
  return (
    <div className="text-center py-20">
      <div className="mx-auto w-24 h-24 rounded-full glass grid place-items-center mb-6 glow-purple">
        <svg viewBox="0 0 64 64" className="w-10 h-10 text-[#8C30F5]" fill="none" stroke="currentColor" strokeWidth="2">
          <circle cx="32" cy="32" r="22" />
          <path d="M22 32h20M32 22v20" />
        </svg>
      </div>
      <h3 className="font-display text-2xl tracking-wide">{title}</h3>
      {subtitle && <p className="mt-2 text-white/55 font-editorial italic">{subtitle}</p>}
      {action && <div className="mt-6">{action}</div>}
    </div>
  );
}

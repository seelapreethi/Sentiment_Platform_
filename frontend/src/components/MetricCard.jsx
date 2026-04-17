export default function MetricCard({ title, value, tone = "neutral", icon }) {
  const toneClasses = {
    positive: "from-emerald-500/20 to-emerald-700/5 border-emerald-400/30",
    negative: "from-rose-500/20 to-rose-700/5 border-rose-400/30",
    neutral: "from-slate-500/20 to-slate-700/5 border-slate-300/20",
    total: "from-violet-500/20 to-indigo-700/5 border-violet-400/30",
  };

  return (
    <div className={`rounded-2xl border bg-gradient-to-br p-5 shadow-lg transition hover:-translate-y-0.5 hover:shadow-xl ${toneClasses[tone] || toneClasses.neutral}`}>
      <div className="flex items-center justify-between">
        <p className="text-xs uppercase tracking-[0.2em] text-slate-300">{title}</p>
        <span className="text-lg">{icon}</span>
      </div>
      <p className="mt-4 text-3xl font-semibold text-white tabular-nums">{Number(value || 0).toLocaleString()}</p>
    </div>
  );
}

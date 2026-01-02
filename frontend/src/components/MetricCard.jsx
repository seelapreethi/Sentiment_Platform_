export default function MetricCard({ title, value }) {
  return (
    <div className="bg-gray-800 rounded-lg p-6 text-center border border-gray-700 shadow-lg">
      <p className="text-gray-400 text-xs uppercase tracking-widest mb-1">{title}</p>
      <p className="text-3xl font-bold text-white tabular-nums">
        {value.toLocaleString()}
      </p>
    </div>
  );
}
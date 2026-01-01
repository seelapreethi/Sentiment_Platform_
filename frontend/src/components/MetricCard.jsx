export default function MetricCard({ title, value }) {
  return (
    <div className="bg-gray-800 rounded-lg p-4 text-center">
      <p className="text-gray-400">{title}</p>
      <p className="text-2xl font-bold">{value}</p>
    </div>
  );
}

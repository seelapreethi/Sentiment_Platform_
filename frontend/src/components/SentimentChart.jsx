import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from "recharts";

export default function SentimentChart({ data }) {
  const formatted = (data || []).map((point) => ({
    ...point,
    timestamp: new Date(point.timestamp).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
  }));

  return (
    <div className="panel h-[360px]">
      <h3 className="panel-title">Live Trend</h3>
      {formatted.length === 0 ? (
        <p className="empty-state">Waiting for live stream...</p>
      ) : (
        <ResponsiveContainer width="100%" height="88%">
          <LineChart data={formatted}>
            <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
            <XAxis dataKey="timestamp" stroke="#94a3b8" />
            <YAxis stroke="#94a3b8" allowDecimals={false} />
            <Tooltip />
            <Legend />
            <Line type="monotone" dataKey="positive" stroke="#22c55e" strokeWidth={2} dot={false} />
            <Line type="monotone" dataKey="negative" stroke="#f43f5e" strokeWidth={2} dot={false} />
            <Line type="monotone" dataKey="neutral" stroke="#94a3b8" strokeWidth={2} dot={false} />
          </LineChart>
        </ResponsiveContainer>
      )}
    </div>
  );
}

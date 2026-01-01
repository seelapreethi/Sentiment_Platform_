import { useEffect, useState } from "react";
import {
  PieChart,
  Pie,
  Cell,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from "recharts";
import RecentFeed from "./RecentFeed";

const WS_URL = "ws://localhost:8000/ws/sentiment";

const COLORS = {
  positive: "#22c55e",
  negative: "#ef4444",
  neutral: "#a3a3a3",
};

export default function Dashboard() {
  const [metrics, setMetrics] = useState({
    total: 0,
    positive: 0,
    negative: 0,
    neutral: 0,
  });

  const [posts, setPosts] = useState([]);
  const [status, setStatus] = useState("connecting");

  useEffect(() => {
    const ws = new WebSocket(WS_URL);

    ws.onopen = () => setStatus("connected");

    ws.onmessage = (event) => {
      const msg = JSON.parse(event.data);

      if (msg.type === "sentiment_update") {
        setMetrics({
          total: msg.total,
          positive: msg.data.positive,
          negative: msg.data.negative,
          neutral: msg.data.neutral,
        });
      }

      if (msg.type === "post") {
        setPosts((prev) => [msg, ...prev].slice(0, 20));
      }
    };

    ws.onerror = () => setStatus("error");
    ws.onclose = () => setStatus("disconnected");

    return () => ws.close();
  }, []);

  const chartData = [
    { name: "Positive", value: metrics.positive, key: "positive" },
    { name: "Negative", value: metrics.negative, key: "negative" },
    { name: "Neutral", value: metrics.neutral, key: "neutral" },
  ];

  return (
    <div className="min-h-screen bg-gray-900 text-white p-6">
      <h1 className="text-2xl font-bold mb-2">
        Real-Time Sentiment Analysis Dashboard
      </h1>

      <p className="text-sm mb-4">
        Status:{" "}
        <span className="text-green-400">● {status}</span>
      </p>

      {/* METRICS */}
      <div className="grid grid-cols-4 gap-4 mb-6">
        <Metric label="Total" value={metrics.total} />
        <Metric label="Positive" value={metrics.positive} />
        <Metric label="Negative" value={metrics.negative} />
        <Metric label="Neutral" value={metrics.neutral} />
      </div>

      {/* MAIN GRID */}
      <div className="grid grid-cols-3 gap-6">
        {/* CHART */}
        <div className="col-span-2 bg-gray-800 rounded-lg p-4 h-[350px]">
          <h2 className="text-lg font-semibold mb-3">
            Live Sentiment Distribution
          </h2>

          <ResponsiveContainer width="100%" height="100%">
            <PieChart>
              <Pie
                data={chartData}
                dataKey="value"
                nameKey="name"
                innerRadius={70}
                outerRadius={120}
              >
                {chartData.map((e) => (
                  <Cell key={e.key} fill={COLORS[e.key]} />
                ))}
              </Pie>
              <Tooltip />
              <Legend />
            </PieChart>
          </ResponsiveContainer>
        </div>

        {/* FEED */}
        <RecentFeed posts={posts} />
      </div>
    </div>
  );
}

function Metric({ label, value }) {
  return (
    <div className="bg-gray-800 rounded p-4 text-center">
      <p className="text-sm text-gray-400">{label}</p>
      <p className="text-2xl font-bold">{value}</p>
    </div>
  );
}

import { useEffect, useState } from "react";
import DistributionChart from "./DistributionChart";
import RecentFeed from "./RecentFeed";
import SentimentChart from "./SentimentChart";
import MetricCard from "./MetricCard";

const WS_URL = "ws://localhost:8000/ws/sentiment";

export default function Dashboard() {
  const [metrics, setMetrics] = useState({ total: 0, positive: 0, negative: 0, neutral: 0 });
  const [posts, setPosts] = useState([]);
  const [trendData, setTrendData] = useState([]);
  const [lastUpdate, setLastUpdate] = useState(new Date().toLocaleTimeString());
  const [status, setStatus] = useState("Connecting...");

  useEffect(() => {
    const ws = new WebSocket(WS_URL);

    ws.onopen = () => setStatus("Live");
    
    ws.onmessage = (event) => {
      const msg = JSON.parse(event.data);
      setLastUpdate(new Date().toLocaleTimeString());

      // Handle Metrics & Trend (Matches your backend object structure)
      if (msg.type === "sentiment_update") {
        setMetrics({
          total: msg.total || 0,
          positive: msg.data?.positive || 0,
          negative: msg.data?.negative || 0,
          neutral: msg.data?.neutral || 0,
        });
        
        // If your backend sends a trend object for the line chart
        if (msg.trend) {
           setTrendData((prev) => [...prev.slice(-23), msg.trend]);
        }
      }

      // Handle Live Posts for the Feed
      if (msg.type === "post") {
        setPosts((prev) => [msg, ...prev].slice(0, 20));
      }
    };

    ws.onerror = () => setStatus("Error");
    ws.onclose = () => setStatus("Offline");

    return () => ws.close();
  }, []);

  return (
    <div className="min-h-screen bg-gray-900 text-white p-6 flex flex-col gap-6">
      {/* HEADER SECTION */}
      <div className="border-b border-gray-700 pb-4">
        <h1 className="text-2xl font-bold">Real-Time Sentiment Analysis Dashboard</h1>
        <div className="flex gap-6 mt-2 text-sm">
          <span className="flex items-center gap-2">
            Status: <span className={status === "Live" ? "text-green-400" : "text-red-400"}>● {status}</span>
          </span>
          <span className="text-gray-400">Last Update: {lastUpdate}</span>
        </div>
      </div>

      {/* TOP ROW: PIE CHART & FEED */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-gray-800 rounded-lg p-4 h-[400px]">
          <h2 className="text-lg font-semibold mb-4 text-center">Distribution</h2>
          <DistributionChart data={metrics} />
        </div>
        <RecentFeed posts={posts} />
      </div>

      {/* MIDDLE ROW: LINE CHART */}
      <div className="bg-gray-800 rounded-lg p-4">
        <h2 className="text-lg font-semibold mb-4">Sentiment Trend Over Time</h2>
        <SentimentChart data={trendData} />
      </div>

      {/* BOTTOM ROW: METRICS */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <MetricCard title="Total" value={metrics.total} />
        <MetricCard title="Positive" value={metrics.positive} />
        <MetricCard title="Negative" value={metrics.negative} />
        <MetricCard title="Neutral" value={metrics.neutral} />
      </div>
    </div>
  );
}
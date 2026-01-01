import React from "react";
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from "recharts";

const COLORS = { positive: "#10b981", negative: "#ef4444", neutral: "#6b7280" };

function SentimentChart({ data }) {
  if (!data || data.length === 0) return <p>No data</p>;

  const formattedData = data.map(d => ({
    ...d,
    timestamp: new Date(d.timestamp).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })
  }));

  return (
    <div className="bg-gray-800 rounded-lg p-4">
      <h3 className="text-lg font-semibold mb-4">Sentiment Trend (Last 24 Hours)</h3>
      <ResponsiveContainer width="100%" height={300}>
        <LineChart data={formattedData}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey="timestamp" />
          <YAxis />
          <Tooltip />
          <Legend />
          <Line type="monotone" dataKey="positive" stroke={COLORS.positive} />
          <Line type="monotone" dataKey="negative" stroke={COLORS.negative} />
          <Line type="monotone" dataKey="neutral" stroke={COLORS.neutral} />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}

export default SentimentChart;

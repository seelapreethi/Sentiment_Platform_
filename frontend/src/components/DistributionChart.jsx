import { PieChart, Pie, Cell, Tooltip, ResponsiveContainer } from "recharts";

const COLORS = { positive: "#22c55e", negative: "#f43f5e", neutral: "#a1a1aa" };

export default function DistributionChart({ data }) {
  const chartData = [
    { name: "positive", value: data?.positive || 0 },
    { name: "negative", value: data?.negative || 0 },
    { name: "neutral", value: data?.neutral || 0 },
  ];

  const hasData = chartData.some((item) => item.value > 0);

  return (
    <div className="panel h-[340px]">
      <h3 className="panel-title">Sentiment Distribution</h3>
      {!hasData ? (
        <p className="empty-state">No sentiment data yet.</p>
      ) : (
        <ResponsiveContainer width="100%" height="90%">
          <PieChart>
            <Pie data={chartData} dataKey="value" nameKey="name" cx="50%" cy="50%" innerRadius={55} outerRadius={95} label>
              {chartData.map((entry) => (
                <Cell key={entry.name} fill={COLORS[entry.name]} />
              ))}
            </Pie>
            <Tooltip />
          </PieChart>
        </ResponsiveContainer>
      )}
    </div>
  );
}

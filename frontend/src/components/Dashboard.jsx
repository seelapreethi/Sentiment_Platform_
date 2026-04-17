import { useEffect, useMemo, useState } from "react";

import DistributionChart from "./DistributionChart";
import MetricCard from "./MetricCard";
import RecentFeed from "./RecentFeed";
import SentimentChart from "./SentimentChart";
import { connectWebSocket, createPost, fetchAggregateData, fetchDistribution, fetchHealth, fetchPosts } from "../services/api";

const initialMetrics = { total: 0, positive: 0, negative: 0, neutral: 0 };

export default function Dashboard() {
  const [status, setStatus] = useState("connecting");
  const [health, setHealth] = useState(null);
  const [metrics, setMetrics] = useState(initialMetrics);
  const [trendData, setTrendData] = useState([]);
  const [posts, setPosts] = useState([]);
  const [sourceFilter, setSourceFilter] = useState("");
  const [period, setPeriod] = useState("hour");
  const [form, setForm] = useState({ content: "", source: "manual", author: "demo_user" });
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState("");

  const tone = useMemo(() => {
    if (status === "live") return "text-emerald-300";
    if (status === "error") return "text-rose-300";
    return "text-amber-200";
  }, [status]);

  useEffect(() => {
    let ws;
    let cancelled = false;

    async function bootstrap() {
      try {
        const [serverHealth, distribution, aggregate, recentPosts] = await Promise.all([
          fetchHealth(),
          fetchDistribution(24, sourceFilter),
          fetchAggregateData(period, sourceFilter),
          fetchPosts(10, 0, sourceFilter ? { source: sourceFilter } : {}),
        ]);

        if (cancelled) return;
        setHealth(serverHealth);
        setMetrics({ total: Object.values(distribution).reduce((sum, n) => sum + n, 0), ...distribution });
        setTrendData(aggregate.slice(-24));
        setPosts(
          recentPosts.map((post) => ({
            post_id: post.post_id,
            text: post.content,
            sentiment: post.sentiment || "neutral",
            source: post.source,
            timestamp: post.created_at,
          }))
        );
      } catch {
        if (!cancelled) setError("Could not load initial dashboard data.");
      }

      ws = connectWebSocket(
        (msg) => {
          setStatus("live");
          setError("");

          if (msg.type === "sentiment_update") {
            setMetrics({
              total: msg.total || 0,
              positive: msg.data?.positive || 0,
              negative: msg.data?.negative || 0,
              neutral: msg.data?.neutral || 0,
            });
            if (msg.trend) setTrendData((prev) => [...prev.slice(-35), msg.trend]);
          }

          if (msg.type === "post") {
            setPosts((prev) => [msg, ...prev].slice(0, 20));
          }
        },
        () => {
          setStatus("error");
          setError("WebSocket disconnected. Live updates paused.");
        },
        () => setStatus("offline")
      );
    }

    bootstrap();

    return () => {
      cancelled = true;
      if (ws) ws.close();
    };
  }, [period, sourceFilter]);

  const submitPost = async (event) => {
    event.preventDefault();
    setIsSubmitting(true);
    setError("");
    try {
      await createPost(form);
      setForm((prev) => ({ ...prev, content: "" }));
    } catch (submissionError) {
      setError(submissionError.message || "Failed to submit post.");
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <main className="dashboard-shell">
      <section className="hero">
        <div>
          <p className="eyebrow">Realtime NLP Monitoring</p>
          <h1>Sentiment Intelligence Command Center</h1>
          <p className="hero-copy">
            Production-style dashboard for ingesting social text, analyzing sentiment, and streaming telemetry in real time.
          </p>
        </div>
        <div className="hero-status">
          <span className="text-slate-300">WebSocket:</span>
          <strong className={tone}>● {status.toUpperCase()}</strong>
          <span className="text-slate-300">API:</span>
          <strong className={health?.status === "healthy" ? "text-emerald-300" : "text-amber-200"}>{health?.status || "unknown"}</strong>
        </div>
      </section>

      <section className="controls">
        <label>
          Source
          <select value={sourceFilter} onChange={(e) => setSourceFilter(e.target.value)}>
            <option value="">All</option>
            <option value="manual">Manual</option>
            <option value="twitter">Twitter</option>
            <option value="reddit">Reddit</option>
          </select>
        </label>

        <label>
          Trend Bucket
          <select value={period} onChange={(e) => setPeriod(e.target.value)}>
            <option value="minute">Minute</option>
            <option value="hour">Hour</option>
            <option value="day">Day</option>
          </select>
        </label>
      </section>

      <section className="metrics-grid">
        <MetricCard title="Total" value={metrics.total} tone="total" icon="📈" />
        <MetricCard title="Positive" value={metrics.positive} tone="positive" icon="😊" />
        <MetricCard title="Negative" value={metrics.negative} tone="negative" icon="⚠️" />
        <MetricCard title="Neutral" value={metrics.neutral} tone="neutral" icon="😐" />
      </section>

      <section className="dashboard-grid">
        <SentimentChart data={trendData} />
        <DistributionChart data={metrics} />
        <RecentFeed posts={posts} />
        <form className="panel composer" onSubmit={submitPost}>
          <h3 className="panel-title">Publish Test Post</h3>
          <p className="text-sm text-slate-400">Useful for demos, QA, and local showcase videos.</p>
          <textarea
            value={form.content}
            onChange={(e) => setForm((prev) => ({ ...prev, content: e.target.value }))}
            placeholder="Type a product opinion…"
            minLength={1}
            required
          />
          <div className="composer-row">
            <input value={form.author} onChange={(e) => setForm((prev) => ({ ...prev, author: e.target.value }))} placeholder="Author" required />
            <select value={form.source} onChange={(e) => setForm((prev) => ({ ...prev, source: e.target.value }))}>
              <option value="manual">manual</option>
              <option value="twitter">twitter</option>
              <option value="reddit">reddit</option>
            </select>
          </div>
          <button disabled={isSubmitting || !form.content.trim()} type="submit">
            {isSubmitting ? "Submitting…" : "Submit for Analysis"}
          </button>
          {error ? <p className="form-error">{error}</p> : null}
        </form>
      </section>
    </main>
  );
}

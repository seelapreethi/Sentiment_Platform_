const API_BASE = "http://localhost:8000/api";

export async function fetchPosts(limit = 10, offset = 0, filters = {}) {
  const params = new URLSearchParams({ limit, offset, ...filters });
  const res = await fetch(`${API_BASE}/posts?${params}`);
  return res.json().then(r => r.posts || []);
}

export async function fetchDistribution(hours = 24) {
  const res = await fetch(`${API_BASE}/sentiment/distribution?hours=${hours}`);
  return res.json().then(r => r.distribution || { positive: 0, negative: 0, neutral: 0 });
}

export async function fetchAggregateData(period = "hour") {
  const res = await fetch(`${API_BASE}/sentiment/aggregate?period=${period}`);
  return res.json().then(r => r.data || []);
}

export function connectWebSocket(onMessage, onError, onClose) {
  const ws = new WebSocket("ws://localhost:8000/ws/sentiment");

  ws.onopen = () => console.log("WebSocket connected");
  ws.onmessage = (e) => onMessage(JSON.parse(e.data));
  ws.onerror = (e) => onError(e);
  ws.onclose = onClose;

  return ws;
}

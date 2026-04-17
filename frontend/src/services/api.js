const API_BASE = import.meta.env.VITE_API_URL
  ? `${import.meta.env.VITE_API_URL}/api`
  : "http://localhost:8000/api";

const WS_BASE = import.meta.env.VITE_WS_URL || "ws://localhost:8000/ws/sentiment";

async function request(path, options) {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: { "Content-Type": "application/json", ...(options?.headers || {}) },
    ...options,
  });

  const payload = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error(payload?.detail?.status || payload?.detail || "Request failed");
  }

  return payload;
}

export async function fetchPosts(limit = 10, offset = 0, filters = {}) {
  const params = new URLSearchParams({ limit, offset, ...filters });
  const data = await request(`/posts?${params.toString()}`);
  return data.posts || [];
}

export async function createPost(payload) {
  return request("/posts", { method: "POST", body: JSON.stringify(payload) });
}

export async function fetchDistribution(hours = 24, source = "") {
  const params = new URLSearchParams({ hours, ...(source ? { source } : {}) });
  const data = await request(`/sentiment/distribution?${params.toString()}`);
  return data.distribution || { positive: 0, negative: 0, neutral: 0 };
}

export async function fetchAggregateData(period = "hour", source = "") {
  const params = new URLSearchParams({ period, ...(source ? { source } : {}) });
  const data = await request(`/sentiment/aggregate?${params.toString()}`);
  return data.data || [];
}

export async function fetchHealth() {
  return request("/health");
}

export function connectWebSocket(onMessage, onError, onClose) {
  const ws = new WebSocket(WS_BASE);
  ws.onmessage = (event) => onMessage(JSON.parse(event.data));
  ws.onerror = onError;
  ws.onclose = onClose;
  return ws;
}

export { API_BASE, WS_BASE };

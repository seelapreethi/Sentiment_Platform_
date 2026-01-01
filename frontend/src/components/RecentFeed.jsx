import { useEffect, useState } from "react";

const WS_URL = "ws://localhost:8000/ws/sentiment";

export default function RecentFeed() {
  const [posts, setPosts] = useState([]);

  useEffect(() => {
    const ws = new WebSocket(WS_URL);

    ws.onmessage = (event) => {
      const msg = JSON.parse(event.data);

      // backend DOES NOT send REST posts — only WS
      if (msg.type === "post") {
        setPosts((prev) => [msg, ...prev].slice(0, 20));
      }
    };

    ws.onerror = (e) => console.error("RecentFeed WS error", e);
    return () => ws.close();
  }, []);

  return (
    <div className="bg-gray-800 rounded-lg p-4 h-[350px] overflow-y-auto">
      <h3 className="text-lg font-semibold mb-3">Recent Posts Feed</h3>

      {posts.length === 0 && (
        <p className="text-sm text-gray-400">Waiting for posts…</p>
      )}

      {posts.map((post, idx) => (
        <div
          key={idx}
          className={`mb-3 p-3 rounded border-l-4 ${
            post.sentiment === "positive"
              ? "border-green-500"
              : post.sentiment === "negative"
              ? "border-red-500"
              : "border-gray-400"
          }`}
        >
          <p className="text-sm">{post.text}</p>
          <span className="text-xs text-gray-400">
            {post.sentiment?.toUpperCase()} • {post.timestamp}
          </span>
        </div>
      ))}
    </div>
  );
}

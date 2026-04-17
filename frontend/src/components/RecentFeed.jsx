function sentimentClass(sentiment) {
  if (sentiment === "positive") return "border-emerald-400/70";
  if (sentiment === "negative") return "border-rose-400/70";
  return "border-slate-400/60";
}

export default function RecentFeed({ posts = [] }) {
  return (
    <div className="panel h-[360px]">
      <div className="mb-4 flex items-center justify-between">
        <h3 className="panel-title mb-0">Recent Live Posts</h3>
        <span className="rounded-full bg-emerald-500/20 px-3 py-1 text-xs font-semibold text-emerald-300">Streaming</span>
      </div>
      <div className="h-[290px] overflow-y-auto space-y-3 pr-1">
        {posts.length === 0 ? (
          <p className="empty-state">No events yet. Submit a post to kickstart the stream.</p>
        ) : (
          posts.map((post) => (
            <article key={post.post_id} className={`rounded-xl border-l-4 bg-slate-800/70 p-3 transition hover:bg-slate-800 ${sentimentClass(post.sentiment)}`}>
              <p className="text-sm text-slate-100 leading-6">{post.text}</p>
              <div className="mt-2 flex items-center justify-between text-[11px] uppercase tracking-wider text-slate-400">
                <span>{post.source || "manual"}</span>
                <span>{new Date(post.timestamp).toLocaleTimeString()}</span>
              </div>
            </article>
          ))
        )}
      </div>
    </div>
  );
}

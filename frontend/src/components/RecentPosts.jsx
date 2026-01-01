export default function RecentPosts({ posts }) {
  return (
    <div className="bg-gray-800 rounded-lg p-4 h-64 overflow-y-auto">
      <h3 className="text-lg font-semibold mb-3">Recent Posts</h3>
      {posts.map(p => (
        <div key={p.post_id} className="border-b border-gray-700 mb-2 pb-2">
          <p className="text-sm">{p.content.slice(0, 100)}</p>
          <span className="text-xs text-gray-400">{p.sentiment.label}</span>
        </div>
      ))}
    </div>
  );
}

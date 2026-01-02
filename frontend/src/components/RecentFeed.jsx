export default function RecentFeed({ posts = [] }) {
  return (
    <div className="bg-gray-800 rounded-lg p-4 h-[400px] overflow-hidden flex flex-col">
      <h3 className="text-lg font-semibold mb-3">Recent Posts Feed</h3>
      <div className="flex-1 overflow-y-auto space-y-3 pr-2">
        {posts.length === 0 ? (
          <p className="text-sm text-gray-400 italic text-center mt-10">Waiting for live data...</p>
        ) : (
          posts.map((post, idx) => (
            <div key={idx} className={`p-3 rounded bg-gray-900 border-l-4 ${
              post.sentiment === 'positive' ? 'border-green-500' : 
              post.sentiment === 'negative' ? 'border-red-500' : 'border-gray-500'
            }`}>
              <p className="text-sm leading-relaxed">{post.text}</p>
              <div className="flex justify-between mt-2 text-[10px] text-gray-500 uppercase font-bold">
                <span>{post.sentiment}</span>
                <span>{post.timestamp || new Date().toLocaleTimeString()}</span>
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  );
}
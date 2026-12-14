export default function FeedbackButtons({ messageId, currentFeedback, onFeedback }) {
  if (!messageId || messageId === 'welcome' || String(messageId).startsWith('temp-')) return null

  return (
    <div className="mt-1.5 flex items-center gap-1.5 text-xs text-gray-400">
      <span>Helpful?</span>
      <button
        type="button"
        onClick={() => onFeedback(messageId, 'up')}
        className={`rounded px-1.5 py-0.5 hover:bg-gray-100 ${
          currentFeedback === 'up' ? 'bg-emerald-50 font-semibold text-emerald-600' : ''
        }`}
        title="Helpful"
      >
        👍
      </button>
      <button
        type="button"
        onClick={() => onFeedback(messageId, 'down')}
        className={`rounded px-1.5 py-0.5 hover:bg-gray-100 ${
          currentFeedback === 'down' ? 'bg-red-50 font-semibold text-red-600' : ''
        }`}
        title="Not helpful"
      >
        👎
      </button>
    </div>
  )
}

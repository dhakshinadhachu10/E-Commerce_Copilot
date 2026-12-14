export default function ReviewSummary({ summary }) {
  if (!summary) return null

  const { average_rating, total_reviews, rating_distribution = {}, sentiment_breakdown = {} } = summary

  return (
    <div className="rounded-xl border border-gray-200 bg-white p-5">
      <div className="flex flex-col gap-6 sm:flex-row sm:items-center">
        <div className="text-center sm:w-36">
          <p className="text-4xl font-bold text-gray-900">{average_rating.toFixed(1)}</p>
          <p className="mt-1 text-sm text-amber-500">{'★'.repeat(Math.round(average_rating)) || '☆'}</p>
          <p className="mt-1 text-xs text-gray-500">{total_reviews} review(s)</p>
        </div>

        <div className="flex-1 space-y-1.5">
          {[5, 4, 3, 2, 1].map((star) => {
            const count = rating_distribution[String(star)] || 0
            const pct = total_reviews ? Math.round((count / total_reviews) * 100) : 0
            return (
              <div key={star} className="flex items-center gap-2 text-xs">
                <span className="w-8 text-gray-600">{star} ★</span>
                <div className="h-2 flex-1 overflow-hidden rounded-full bg-gray-100">
                  <div className="h-full bg-amber-400" style={{ width: `${pct}%` }} />
                </div>
                <span className="w-8 text-right text-gray-500">{count}</span>
              </div>
            )
          })}
        </div>

        <div className="space-y-1 text-xs text-gray-600 sm:w-40">
          <p className="font-semibold text-gray-800">AI Review Sentiment</p>
          <p className="text-emerald-600">Positive: {sentiment_breakdown.positive || 0}</p>
          <p className="text-gray-500">Neutral: {sentiment_breakdown.neutral || 0}</p>
          <p className="text-red-500">Negative: {sentiment_breakdown.negative || 0}</p>
        </div>
      </div>
    </div>
  )
}

import useAuth from '../../hooks/useAuth.js'
import Button from '../common/Button.jsx'

export default function ReviewList({ reviews = [], onDelete }) {
  const { user, isAdmin } = useAuth()

  if (!reviews.length) {
    return (
      <div className="rounded-xl border border-dashed border-gray-300 bg-white p-6 text-center text-sm text-gray-500">
        No customer reviews yet. Be the first to share your experience!
      </div>
    )
  }

  return (
    <div className="space-y-3">
      {reviews.map((review) => {
        const canDelete = isAdmin || (user && user.id === review.user_id)
        const badgeColor =
          review.sentiment === 'positive'
            ? 'bg-emerald-50 text-emerald-700'
            : review.sentiment === 'negative'
              ? 'bg-red-50 text-red-700'
              : 'bg-gray-100 text-gray-600'

        return (
          <div key={review.id} className="rounded-xl border border-gray-200 bg-white p-4">
            <div className="flex items-start justify-between gap-2">
              <div>
                <div className="flex items-center gap-2">
                  <span className="font-semibold text-gray-900">{review.user_name}</span>
                  <span className="text-xs text-amber-500">{'★'.repeat(review.rating)}</span>
                  <span className={`rounded-full px-2 py-0.5 text-xs font-medium ${badgeColor}`}>
                    {review.sentiment}
                  </span>
                </div>
                {review.title && <h4 className="mt-1 text-sm font-semibold text-gray-800">{review.title}</h4>}
              </div>
              {canDelete && onDelete && (
                <Button variant="ghost" size="sm" onClick={() => onDelete(review.id)}>
                  Delete
                </Button>
              )}
            </div>
            <p className="mt-2 text-sm text-gray-600">{review.comment}</p>
          </div>
        )
      })}
    </div>
  )
}

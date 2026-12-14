import { useState } from 'react'
import Button from '../common/Button.jsx'
import Input from '../common/Input.jsx'

export default function ReviewForm({ onSubmit, submitting }) {
  const [rating, setRating] = useState(5)
  const [title, setTitle] = useState('')
  const [comment, setComment] = useState('')
  const [error, setError] = useState('')

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (comment.trim().length < 3) {
      setError('Please write at least 3 characters.')
      return
    }
    setError('')
    try {
      await onSubmit({ rating: Number(rating), title: title.trim(), comment: comment.trim() })
      setTitle('')
      setComment('')
      setRating(5)
    } catch (err) {
      setError(err.message)
    }
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-3 rounded-xl border border-gray-200 bg-white p-5">
      <h3 className="text-base font-semibold text-gray-900">Write a Review</h3>
      {error && <p className="text-sm text-red-600">{error}</p>}

      <div className="space-y-1">
        <label className="block text-sm font-medium text-gray-700">Rating</label>
        <select
          value={rating}
          onChange={(e) => setRating(Number(e.target.value))}
          className="rounded-lg border border-gray-300 bg-white px-3 py-2 text-sm"
        >
          {[5, 4, 3, 2, 1].map((n) => (
            <option key={n} value={n}>
              {n} Star{n > 1 ? 's' : ''}
            </option>
          ))}
        </select>
      </div>

      <Input
        label="Headline (optional)"
        value={title}
        onChange={(e) => setTitle(e.target.value)}
        placeholder="Great grip on wet trails"
      />

      <div className="space-y-1">
        <label className="block text-sm font-medium text-gray-700">Review</label>
        <textarea
          rows={3}
          value={comment}
          onChange={(e) => setComment(e.target.value)}
          placeholder="Share how this product worked for you..."
          className="w-full rounded-lg border border-gray-300 px-3 py-2 text-sm focus:border-indigo-500 focus:outline-none"
        />
      </div>

      <Button type="submit" disabled={submitting}>
        {submitting ? 'Submitting...' : 'Submit Review'}
      </Button>
    </form>
  )
}

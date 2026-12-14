import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import Button from '../common/Button.jsx'

export default function ConfirmAction({ action, messageId, onResolve }) {
  const [busy, setBusy] = useState(false)
  const [err, setErr] = useState('')
  const navigate = useNavigate()

  if (!action) return null

  if (action.status !== 'pending') {
    return (
      <p className="mt-2 rounded bg-gray-100 px-2.5 py-1 text-xs text-gray-600">
        Action {action.status === 'confirmed' ? 'confirmed ✓' : 'dismissed'}
      </p>
    )
  }

  const handleConfirm = async (confirm) => {
    setBusy(true)
    setErr('')
    try {
      if (confirm && action.type === 'compare_products') {
        await onResolve(messageId, true)
        const ids = action.payload?.product_ids || []
        if (ids.length) navigate(`/compare?ids=${ids.join(',')}`)
        return
      }
      await onResolve(messageId, confirm)
    } catch (error) {
      setErr(error.message)
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="mt-2 space-y-2 rounded-lg border border-indigo-200 bg-indigo-50 p-2.5">
      <p className="text-xs font-medium text-indigo-900">{action.label}</p>
      {err && <p className="text-xs text-red-600">{err}</p>}
      <div className="flex gap-2">
        <Button size="sm" disabled={busy} onClick={() => handleConfirm(true)}>
          Confirm
        </Button>
        <Button size="sm" variant="secondary" disabled={busy} onClick={() => handleConfirm(false)}>
          Dismiss
        </Button>
      </div>
    </div>
  )
}

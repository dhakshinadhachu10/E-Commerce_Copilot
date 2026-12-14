import { useState } from 'react'
import Button from '../common/Button.jsx'

export default function ChatInput({ onSend, disabled }) {
  const [text, setText] = useState('')

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (!text.trim() || disabled) return
    const current = text
    setText('')
    await onSend(current)
  }

  return (
    <form onSubmit={handleSubmit} className="flex gap-2 border-t border-gray-200 bg-white p-3">
      <input
        type="text"
        value={text}
        onChange={(e) => setText(e.target.value)}
        placeholder="Ask e.g. 'waterproof shoes under 3000'..."
        disabled={disabled}
        className="flex-1 rounded-lg border border-gray-300 px-3 py-2 text-sm focus:border-indigo-500 focus:outline-none"
      />
      <Button type="submit" size="sm" disabled={disabled || !text.trim()}>
        {disabled ? '...' : 'Send'}
      </Button>
    </form>
  )
}

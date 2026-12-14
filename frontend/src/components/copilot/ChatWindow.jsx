import { useEffect, useRef } from 'react'
import useChat from '../../hooks/useChat.js'
import ChatInput from './ChatInput.jsx'
import MessageBubble from './MessageBubble.jsx'

const QUICK_PROMPTS = [
  'Waterproof shoes under 3000',
  'Compare TrailRun vs CityWalk',
  'What is your return policy?',
]

export default function ChatWindow() {
  const {
    isOpen,
    setIsOpen,
    messages,
    sending,
    error,
    sendMessage,
    submitFeedback,
    resolveAction,
    resetChat,
  } = useChat()

  const endRef = useRef(null)

  useEffect(() => {
    if (isOpen) {
      endRef.current?.scrollIntoView({ behavior: 'smooth' })
    }
  }, [messages, isOpen])

  if (!isOpen) {
    return (
      <button
        type="button"
        onClick={() => setIsOpen(true)}
        className="fixed bottom-5 right-5 z-40 flex items-center gap-2 rounded-full bg-indigo-600 px-4 py-3 text-sm font-semibold text-white shadow-lg transition hover:bg-indigo-700"
      >
        <span>✨</span>
        <span>Ask Copilot</span>
      </button>
    )
  }

  return (
    <aside className="fixed bottom-4 right-4 z-50 flex h-[540px] w-[min(400px,calc(100vw-2rem))] flex-col overflow-hidden rounded-2xl border border-gray-200 bg-white shadow-2xl">
      <div className="flex items-center justify-between bg-indigo-700 px-4 py-3 text-white">
        <div>
          <h3 className="text-sm font-semibold">✨ Shopping Copilot</h3>
          <p className="text-[11px] text-indigo-100">AI search, comparisons & cart help</p>
        </div>
        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={resetChat}
            className="rounded px-2 py-1 text-xs text-indigo-100 hover:bg-indigo-600"
          >
            New
          </button>
          <button
            type="button"
            onClick={() => setIsOpen(false)}
            className="rounded px-2 py-1 text-sm hover:bg-indigo-600"
            aria-label="Close copilot"
          >
            ✕
          </button>
        </div>
      </div>

      <div className="flex-1 space-y-3 overflow-y-auto p-3">
        {messages.map((msg) => (
          <MessageBubble
            key={msg.id}
            message={msg}
            onFeedback={submitFeedback}
            onResolveAction={resolveAction}
            onCloseDrawer={() => setIsOpen(false)}
          />
        ))}
        {error && <p className="rounded bg-red-50 p-2 text-xs text-red-600">{error}</p>}
        <div ref={endRef} />
      </div>

      <div className="flex flex-wrap gap-1.5 border-t border-gray-100 bg-gray-50 px-3 py-2">
        {QUICK_PROMPTS.map((q) => (
          <button
            key={q}
            type="button"
            disabled={sending}
            onClick={() => sendMessage(q)}
            className="rounded-full border border-gray-200 bg-white px-2.5 py-1 text-[11px] text-gray-700 hover:border-indigo-300 hover:text-indigo-700"
          >
            {q}
          </button>
        ))}
      </div>

      <ChatInput onSend={sendMessage} disabled={sending} />
    </aside>
  )
}

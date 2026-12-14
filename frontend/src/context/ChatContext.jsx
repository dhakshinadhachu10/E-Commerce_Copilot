import { createContext, useCallback, useState } from 'react'
import useCart from '../hooks/useCart.js'
import * as chatService from '../services/chatService.js'

export const ChatContext = createContext(null)

export function ChatProvider({ children }) {
  const { refreshCart } = useCart()
  const [isOpen, setIsOpen] = useState(false)
  const [conversationId, setConversationId] = useState(null)
  const [messages, setMessages] = useState([
    {
      id: 'welcome',
      role: 'assistant',
      content:
        'Hi! I am your Shopping Copilot. Ask me to search products by budget, compare items, or add products to your cart.',
      products: [],
      pending_action: null,
      feedback: null,
    },
  ])
  const [sending, setSending] = useState(false)
  const [error, setError] = useState('')

  const sendMessage = useCallback(
    async (text) => {
      const trimmed = text.trim()
      if (!trimmed) return
      setError('')
      setSending(true)
      const tempId = `temp-${Date.now()}`
      setMessages((prev) => [...prev, { id: tempId, role: 'user', content: trimmed, products: [] }])

      try {
        const res = await chatService.sendChatMessage(trimmed, conversationId)
        setConversationId(res.conversation_id)
        setMessages((prev) => [
          ...prev.filter((m) => m.id !== tempId),
          res.user_message,
          res.assistant_message,
        ])
      } catch (err) {
        setError(err.message)
      } finally {
        setSending(false)
      }
    },
    [conversationId],
  )

  const submitFeedback = useCallback(async (messageId, feedback) => {
    const updated = await chatService.sendFeedback(messageId, feedback)
    setMessages((prev) => prev.map((m) => (m.id === messageId ? updated : m)))
  }, [])

  const resolveAction = useCallback(
    async (messageId, confirm) => {
      const updated = await chatService.confirmChatAction(messageId, confirm)
      setMessages((prev) => prev.map((m) => (m.id === messageId ? updated : m)))
      if (confirm && updated?.pending_action?.type === 'add_to_cart') {
        await refreshCart()
      }
      return updated
    },
    [refreshCart],
  )

  const resetChat = useCallback(() => {
    setConversationId(null)
    setError('')
    setMessages([
      {
        id: 'welcome',
        role: 'assistant',
        content: 'Started a new shopping chat! How can I help you today?',
        products: [],
        pending_action: null,
        feedback: null,
      },
    ])
  }, [])

  return (
    <ChatContext.Provider
      value={{
        isOpen,
        setIsOpen,
        conversationId,
        messages,
        sending,
        error,
        sendMessage,
        submitFeedback,
        resolveAction,
        resetChat,
      }}
    >
      {children}
    </ChatContext.Provider>
  )
}

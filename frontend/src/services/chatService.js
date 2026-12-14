import apiClient from './apiClient.js'

export async function sendChatMessage(message, conversationId = null) {
  const { data } = await apiClient.post('/chat/message', {
    message,
    conversation_id: conversationId,
  })
  return data
}

export async function getConversations() {
  const { data } = await apiClient.get('/chat/conversations')
  return data
}

export async function getConversation(conversationId) {
  const { data } = await apiClient.get(`/chat/conversations/${encodeURIComponent(conversationId)}`)
  return data
}

export async function sendFeedback(messageId, feedback) {
  const { data } = await apiClient.post(`/chat/messages/${encodeURIComponent(messageId)}/feedback`, {
    feedback,
  })
  return data
}

export async function confirmChatAction(messageId, confirm = true) {
  const { data } = await apiClient.post(`/chat/messages/${encodeURIComponent(messageId)}/action`, {
    confirm,
  })
  return data
}

import ChatProductCard from './ChatProductCard.jsx'
import ConfirmAction from './ConfirmAction.jsx'
import FeedbackButtons from './FeedbackButtons.jsx'

export default function MessageBubble({ message, onFeedback, onResolveAction, onCloseDrawer }) {
  const isUser = message.role === 'user'

  return (
    <div className={`flex flex-col ${isUser ? 'items-end' : 'items-start'}`}>
      <div
        className={`max-w-[88%] rounded-2xl px-3.5 py-2.5 text-sm whitespace-pre-line ${
          isUser
            ? 'rounded-br-sm bg-indigo-600 text-white'
            : 'rounded-bl-sm border border-gray-200 bg-gray-50 text-gray-800'
        }`}
      >
        <p>{message.content}</p>

        {!isUser && message.products?.length > 0 && (
          <div className="mt-2.5 space-y-2">
            {message.products.map((p) => (
              <ChatProductCard key={p.id} product={p} onNavigate={onCloseDrawer} />
            ))}
          </div>
        )}

        {!isUser && message.pending_action && (
          <ConfirmAction
            action={message.pending_action}
            messageId={message.id}
            onResolve={onResolveAction}
          />
        )}
      </div>

      {!isUser && (
        <FeedbackButtons
          messageId={message.id}
          currentFeedback={message.feedback}
          onFeedback={onFeedback}
        />
      )}
    </div>
  )
}

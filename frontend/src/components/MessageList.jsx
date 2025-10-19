import { useEffect, useRef } from 'react';
import PropTypes from 'prop-types';
import Message from './Message';
import './MessageList.css';

/**
 * MessageList component - renders conversation history
 * Handles FR-007: Display all messages in chronological order
 * Handles FR-006: Loading indicator
 */
function MessageList({ messages, isLoading }) {
  const messagesEndRef = useRef(null);

  // FR-011: Auto-scroll to latest message
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  if (messages.length === 0 && !isLoading) {
    return (
      <div className="message-list" role="log" aria-label="Chat messages">
        <div className="empty-state" role="status" aria-label="Empty state">
          <p>👋 Welcome to AI Chat!</p>
          <p>Ask me anything to get started.</p>
        </div>
      </div>
    );
  }

  return (
    <div className="message-list" role="log" aria-label="Chat messages" aria-live="polite">
      {messages.map((message) => (
        <Message key={message.id} message={message} />
      ))}

      {/* FR-006: Loading indicator while AI is generating response */}
      {isLoading && (
        <div className="loading-indicator" role="status" aria-live="polite" aria-label="AI is thinking">
          <div className="typing-dots" aria-hidden="true">
            <span></span>
            <span></span>
            <span></span>
          </div>
          <p>AI is thinking...</p>
        </div>
      )}

      <div ref={messagesEndRef} aria-hidden="true" />
    </div>
  );
}

MessageList.propTypes = {
  messages: PropTypes.arrayOf(
    PropTypes.shape({
      id: PropTypes.string.isRequired,
      content: PropTypes.string.isRequired,
      sender: PropTypes.oneOf(['user', 'ai']).isRequired,
      timestamp: PropTypes.string.isRequired,
      status: PropTypes.oneOf(['sending', 'sent', 'error']).isRequired
    })
  ).isRequired,
  isLoading: PropTypes.bool.isRequired
};

export default MessageList;

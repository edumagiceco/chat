import { memo } from 'react';
import PropTypes from 'prop-types';
import './Message.css';

/**
 * Message component - renders a single message (user or AI)
 * Handles FR-005: Visual distinction between user and AI messages
 * Handles FR-012: Timestamp display
 * T064: Optimized with React.memo for 50+ messages performance
 */
function Message({ message }) {
  const { content, sender, timestamp, status } = message;

  // Format timestamp
  const formatTimestamp = (isoString) => {
    const date = new Date(isoString);
    return new Intl.DateTimeFormat('en-US', {
      hour: '2-digit',
      minute: '2-digit',
      second: '2-digit'
    }).format(date);
  };

  return (
    <div
      className={`message message-${sender}`}
      role="article"
      aria-label={`${sender === 'user' ? 'Your' : 'AI'} message from ${formatTimestamp(timestamp)}`}
    >
      <div className="message-header">
        <span className="message-sender" aria-label="Message sender">
          {sender === 'user' ? 'You' : 'AI Assistant'}
        </span>
        <span className="message-timestamp" aria-label="Message timestamp">
          {formatTimestamp(timestamp)}
        </span>
      </div>
      <div className="message-content" aria-label="Message content">
        {content}
      </div>
      {status === 'error' && (
        <div className="message-error" role="alert" aria-live="polite">
          ⚠️ Error occurred
        </div>
      )}
    </div>
  );
}

Message.propTypes = {
  message: PropTypes.shape({
    id: PropTypes.string.isRequired,
    content: PropTypes.string.isRequired,
    sender: PropTypes.oneOf(['user', 'ai']).isRequired,
    timestamp: PropTypes.string.isRequired,
    status: PropTypes.oneOf(['sending', 'sent', 'error']).isRequired
  }).isRequired
};

// T064: Export memoized version for performance optimization
export default memo(Message);

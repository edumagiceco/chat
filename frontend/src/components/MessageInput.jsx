import { useState } from 'react';
import PropTypes from 'prop-types';
import './MessageInput.css';

/**
 * MessageInput component - handles user input
 * Handles FR-013: Keyboard navigation (Enter, Tab, Esc)
 * Handles FR-010: Prevent empty message submission
 */
function MessageInput({ onSendMessage, isLoading }) {
  const [input, setInput] = useState('');

  const handleSubmit = (e) => {
    e.preventDefault();

    // FR-010: Prevent empty message submission
    const trimmedInput = input.trim();
    if (!trimmedInput || isLoading) {
      return;
    }

    onSendMessage(trimmedInput);
    setInput('');
  };

  const handleKeyDown = (e) => {
    // FR-013: Enter to send (without Shift)
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmit(e);
    }

    // FR-013: Esc to clear input
    if (e.key === 'Escape') {
      setInput('');
    }
  };

  return (
    <form className="message-input-form" onSubmit={handleSubmit}>
      <textarea
        className="message-input"
        value={input}
        onChange={(e) => setInput(e.target.value)}
        onKeyDown={handleKeyDown}
        placeholder="Ask me anything... (Press Enter to send, Shift+Enter for new line, Esc to clear)"
        disabled={isLoading}
        rows={3}
        maxLength={5000}
        aria-label="Message input"
      />
      <button
        type="submit"
        className="send-button"
        disabled={!input.trim() || isLoading}
        aria-label="Send message"
      >
        {isLoading ? 'Sending...' : 'Send'}
      </button>
    </form>
  );
}

MessageInput.propTypes = {
  onSendMessage: PropTypes.func.isRequired,
  isLoading: PropTypes.bool.isRequired
};

export default MessageInput;

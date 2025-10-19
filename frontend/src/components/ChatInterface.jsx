import { useEffect } from 'react';
import { useChat } from '../contexts/ChatContext';
import { sendMessage as sendMessageAPI, getMessages, deleteConversation } from '../services/apiClient';
import MessageList from './MessageList';
import MessageInput from './MessageInput';
import './ChatInterface.css';

/**
 * ChatInterface - main chat component integrating MessageList and MessageInput
 * Handles message sending and state management
 */
function ChatInterface() {
  const {
    messages,
    setMessages,
    conversationId,
    setConversationId,
    isLoading,
    setIsLoading,
    error,
    setError
  } = useChat();

  // Load conversation on mount if conversationId exists in localStorage
  useEffect(() => {
    const storedConversationId = localStorage.getItem('conversationId');
    if (storedConversationId) {
      setConversationId(storedConversationId);
      loadConversation(storedConversationId);
    }
  }, []);

  const loadConversation = async (convId) => {
    try {
      const response = await getMessages(convId);
      setMessages(response.messages || []);
    } catch (err) {
      console.error('Failed to load conversation:', err);
      // Clear invalid conversation ID
      localStorage.removeItem('conversationId');
      setConversationId(null);
    }
  };

  const handleSendMessage = async (content) => {
    setIsLoading(true);
    setError(null);

    try {
      // Call backend API
      const response = await sendMessageAPI(conversationId, content);

      // Update conversation ID if new
      if (!conversationId) {
        setConversationId(response.conversation_id);
        localStorage.setItem('conversationId', response.conversation_id);
      }

      // Add both user and AI messages to state
      setMessages((prev) => [
        ...prev,
        response.user_message,
        response.ai_message
      ]);

    } catch (err) {
      setError(err.message);
      console.error('Error sending message:', err);

      // Show error to user
      alert(`Failed to send message: ${err.message}`);

    } finally {
      setIsLoading(false);
    }
  };

  /**
   * Handle starting a new conversation
   * T056: Confirmation dialog before clearing
   * T057: Clear conversation state and localStorage
   */
  const handleNewConversation = async () => {
    // T056: Show confirmation dialog
    const confirmNew = window.confirm(
      '새 대화를 시작하시겠습니까? 현재 대화 내용은 서버에 저장되어 있으며 나중에 다시 볼 수 있습니다.'
    );

    if (!confirmNew) {
      return;
    }

    try {
      // T057: Clear conversation state
      setMessages([]);
      setConversationId(null);
      localStorage.removeItem('conversationId');
      setError(null);

      // Note: We don't delete the conversation from the server
      // It's preserved for future access (User Story 2)
      // If you want to delete it, uncomment:
      // if (conversationId) {
      //   await deleteConversation(conversationId);
      // }

    } catch (err) {
      console.error('Error starting new conversation:', err);
      alert(`Failed to start new conversation: ${err.message}`);
    }
  };

  return (
    <div className="chat-interface">
      {/* T054: Header with "New Conversation" button */}
      <div className="chat-header">
        <h1>AI Chat Interface</h1>
        <button
          className="new-conversation-btn"
          onClick={handleNewConversation}
          disabled={isLoading || messages.length === 0}
          title="Start a new conversation"
        >
          ➕ New Conversation
        </button>
      </div>

      <MessageList messages={messages} isLoading={isLoading} />
      <MessageInput onSendMessage={handleSendMessage} isLoading={isLoading} />

      {error && (
        <div className="error-banner">
          ⚠️ {error}
        </div>
      )}
    </div>
  );
}

export default ChatInterface;

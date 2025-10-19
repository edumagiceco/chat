import { createContext, useContext, useState, useEffect } from 'react';
import { getMessages } from '../services/apiClient';

const ChatContext = createContext();

const CONVERSATION_ID_KEY = 'conversationId';

export function ChatProvider({ children }) {
  const [messages, setMessages] = useState([]);
  const [conversationId, setConversationId] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);

  /**
   * Load conversation from localStorage on mount
   */
  useEffect(() => {
    const storedConversationId = localStorage.getItem(CONVERSATION_ID_KEY);
    if (storedConversationId) {
      setConversationId(storedConversationId);
      loadConversation(storedConversationId);
    }
  }, []);

  /**
   * Persist conversation ID to localStorage whenever it changes
   */
  useEffect(() => {
    if (conversationId) {
      localStorage.setItem(CONVERSATION_ID_KEY, conversationId);
    } else {
      localStorage.removeItem(CONVERSATION_ID_KEY);
    }
  }, [conversationId]);

  /**
   * Load conversation messages from the backend
   * @param {string} id - Conversation ID to load
   */
  const loadConversation = async (id) => {
    if (!id) return;

    try {
      setIsLoading(true);
      setError(null);
      const response = await getMessages(id);
      setMessages(response.messages || []);
    } catch (err) {
      console.error('Failed to load conversation:', err);
      setError(err.message);
      // If conversation not found, clear stored ID
      if (err.message.includes('404') || err.message.includes('not found')) {
        localStorage.removeItem(CONVERSATION_ID_KEY);
        setConversationId(null);
        setMessages([]);
      }
    } finally {
      setIsLoading(false);
    }
  };

  const value = {
    messages,
    setMessages,
    conversationId,
    setConversationId,
    isLoading,
    setIsLoading,
    error,
    setError,
    loadConversation
  };

  return (
    <ChatContext.Provider value={value}>
      {children}
    </ChatContext.Provider>
  );
}

export function useChat() {
  const context = useContext(ChatContext);
  if (!context) {
    throw new Error('useChat must be used within ChatProvider');
  }
  return context;
}

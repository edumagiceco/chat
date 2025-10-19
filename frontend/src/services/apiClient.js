/**
 * API client for backend communication
 */

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

/**
 * Send a message and receive AI response
 * @param {string|null} conversationId - Conversation ID (null for new conversation)
 * @param {string} content - Message content
 * @returns {Promise<Object>} Chat response with conversation_id, user_message, ai_message
 */
export async function sendMessage(conversationId, content) {
  const response = await fetch(`${API_BASE_URL}/api/chat`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      conversation_id: conversationId,
      content
    })
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: 'Unknown error' }));
    throw new Error(error.detail?.message || error.detail || 'Failed to send message');
  }

  return await response.json();
}

/**
 * Get messages for a conversation
 * @param {string} conversationId - Conversation ID
 * @returns {Promise<Object>} Messages list response
 */
export async function getMessages(conversationId) {
  const response = await fetch(
    `${API_BASE_URL}/api/conversations/${conversationId}/messages`
  );

  if (!response.ok) {
    if (response.status === 404) return { messages: [], total: 0 };
    throw new Error('Failed to fetch messages');
  }

  return await response.json();
}

/**
 * Delete a conversation
 * @param {string} conversationId - Conversation ID
 */
export async function deleteConversation(conversationId) {
  const response = await fetch(
    `${API_BASE_URL}/api/conversations/${conversationId}`,
    { method: 'DELETE' }
  );

  if (!response.ok && response.status !== 404) {
    throw new Error('Failed to delete conversation');
  }
}

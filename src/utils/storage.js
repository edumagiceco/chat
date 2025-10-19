const STORAGE_KEY = 'ai_tutor_conversation';

/**
 * Save conversation to localStorage
 * @param {Object} conversation - Conversation object to save
 */
export function saveConversation(conversation) {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(conversation));
  } catch (error) {
    console.error('Failed to save conversation:', error);
    // Handle quota exceeded or other storage errors
    if (error.name === 'QuotaExceededError') {
      alert('Storage quota exceeded. Please clear some conversations.');
    }
  }
}

/**
 * Load conversation from localStorage
 * @returns {Object|null} Conversation object or null if not found/invalid
 */
export function loadConversation() {
  try {
    const data = localStorage.getItem(STORAGE_KEY);
    return data ? JSON.parse(data) : null;
  } catch (error) {
    console.error('Failed to load conversation:', error);
    // Clear corrupted data
    clearStorage();
    return null;
  }
}

/**
 * Clear conversation from localStorage
 */
export function clearStorage() {
  try {
    localStorage.removeItem(STORAGE_KEY);
  } catch (error) {
    console.error('Failed to clear storage:', error);
  }
}

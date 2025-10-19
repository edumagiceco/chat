/**
 * Query AI service with conversation context
 * @param {Array} messages - Conversation history
 * @param {Object} options - Request options
 * @param {number} options.timeout - Request timeout in ms (default: 30000)
 * @param {number} options.retries - Number of retry attempts (default: 1)
 * @returns {Promise<string>} AI response content
 */
export async function queryAI(messages, options = {}) {
  const { timeout = 30000, retries = 1 } = options;

  const controller = new AbortController();
  const timeoutId = setTimeout(() => controller.abort(), timeout);

  try {
    // Prepare context (last 20 messages per FR-003)
    const context = messages.slice(-20).map(msg => ({
      role: msg.sender === 'user' ? 'user' : 'assistant',
      content: msg.content
    }));

    const response = await fetch('/api/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ messages: context }),
      signal: controller.signal
    });

    clearTimeout(timeoutId);

    if (!response.ok) {
      const error = await response.json().catch(() => ({ error: {} }));

      // Retry if error is retryable and retries remain (FR-009)
      if (error.error?.retryable && retries > 0) {
        console.log('Retrying AI request...');
        await new Promise(resolve => setTimeout(resolve, 1000));
        return queryAI(messages, { ...options, retries: retries - 1 });
      }

      throw new Error(error.error?.message || `HTTP ${response.status}: AI service unavailable`);
    }

    const data = await response.json();
    return data.response?.content || data.content || 'No response from AI';

  } catch (error) {
    clearTimeout(timeoutId);

    if (error.name === 'AbortError') {
      throw new Error('Request timed out after 30 seconds. Please try again.');
    }

    // Retry on network errors if retries remain
    if (retries > 0 && error.message.includes('fetch')) {
      console.log('Retrying after network error...');
      await new Promise(resolve => setTimeout(resolve, 1000));
      return queryAI(messages, { ...options, retries: retries - 1 });
    }

    throw error;
  }
}

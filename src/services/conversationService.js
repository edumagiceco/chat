import { createConversation, createMessage } from '../models/conversation.js';
import { saveConversation, loadConversation } from '../utils/storage.js';
import { queryAI } from './aiService.js';

/**
 * ConversationService manages chat state and AI interactions
 * Extends EventTarget to emit events for UI updates
 */
export class ConversationService extends EventTarget {
  constructor() {
    super();
    this.conversation = loadConversation() || createConversation();
  }

  /**
   * Add a user message and request AI response
   * @param {string} content - User message content
   */
  addUserMessage(content) {
    // Validate input (FR-010: prevent empty messages)
    if (!content || content.trim().length === 0) {
      throw new Error('Message cannot be empty');
    }

    if (content.length > 5000) {
      throw new Error('Message too long (max 5000 characters)');
    }

    // Create and add user message
    const message = createMessage(content.trim(), 'user');
    this.conversation.messages.push(message);
    this.conversation.updatedAt = Date.now();
    saveConversation(this.conversation);

    // Emit event for UI update
    this.dispatchEvent(new CustomEvent('messageAdded', { detail: message }));

    // Automatically request AI response
    this.requestAIResponse();
  }

  /**
   * Request AI response for current conversation
   * @private
   */
  async requestAIResponse() {
    // Emit thinking state
    this.dispatchEvent(new Event('aiThinking'));

    try {
      // Query AI service with retry logic (FR-009)
      const aiContent = await queryAI(this.conversation.messages);

      // Create AI message
      const aiMessage = createMessage(aiContent, 'ai');
      aiMessage.status = 'sent';

      this.conversation.messages.push(aiMessage);
      this.conversation.updatedAt = Date.now();
      saveConversation(this.conversation);

      // Emit success event
      this.dispatchEvent(new CustomEvent('messageAdded', { detail: aiMessage }));

    } catch (error) {
      console.error('AI request failed:', error);

      // Create error message
      const errorMessage = createMessage(
        `Error: ${error.message}. Please try again.`,
        'ai'
      );
      errorMessage.status = 'error';

      this.conversation.messages.push(errorMessage);
      this.conversation.updatedAt = Date.now();
      saveConversation(this.conversation);

      // Emit error events
      this.dispatchEvent(new CustomEvent('messageAdded', { detail: errorMessage }));
      this.dispatchEvent(new CustomEvent('aiError', { detail: error }));
    }
  }

  /**
   * Clear current conversation and start fresh (FR-008)
   */
  clearConversation() {
    this.conversation = createConversation();
    saveConversation(this.conversation);
    this.dispatchEvent(new Event('conversationCleared'));
  }

  /**
   * Get all messages in current conversation
   * @returns {Array} Messages array
   */
  getMessages() {
    return this.conversation.messages;
  }

  /**
   * Get recent messages for context window
   * @param {number} count - Number of recent messages (default: 20)
   * @returns {Array} Recent messages
   */
  getRecentMessages(count = 20) {
    return this.conversation.messages.slice(-count);
  }
}

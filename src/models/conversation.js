/**
 * Message model
 * @typedef {Object} Message
 * @property {string} id - UUID
 * @property {string} content - Message text (1-5000 chars)
 * @property {'user'|'ai'} sender - Who sent the message
 * @property {number} timestamp - Unix timestamp (ms)
 * @property {'sending'|'sent'|'error'} [status] - Delivery status
 */

/**
 * Conversation model
 * @typedef {Object} Conversation
 * @property {string} id - UUID
 * @property {Message[]} messages - Ordered list of messages
 * @property {number} createdAt - Unix timestamp (ms)
 * @property {number} updatedAt - Unix timestamp (ms)
 */

/**
 * Create a new message
 * @param {string} content - Message content
 * @param {'user'|'ai'} sender - Message sender
 * @returns {Message}
 */
export function createMessage(content, sender) {
  if (!content || content.trim().length === 0) {
    throw new Error('Message content cannot be empty');
  }
  if (content.length > 5000) {
    throw new Error('Message content exceeds 5000 characters');
  }
  if (!['user', 'ai'].includes(sender)) {
    throw new Error('Sender must be "user" or "ai"');
  }

  return {
    id: crypto.randomUUID(),
    content: content.trim(),
    sender,
    timestamp: Date.now(),
    status: sender === 'user' ? 'sent' : 'sending'
  };
}

/**
 * Create a new conversation
 * @returns {Conversation}
 */
export function createConversation() {
  const now = Date.now();
  return {
    id: crypto.randomUUID(),
    messages: [],
    createdAt: now,
    updatedAt: now
  };
}

/**
 * Validate a message object
 * @param {any} msg - Message to validate
 * @returns {boolean}
 */
export function isValidMessage(msg) {
  return (
    msg &&
    typeof msg.id === 'string' &&
    typeof msg.content === 'string' &&
    msg.content.length >= 1 &&
    msg.content.length <= 5000 &&
    ['user', 'ai'].includes(msg.sender) &&
    typeof msg.timestamp === 'number' &&
    msg.timestamp > 0
  );
}

/**
 * Validate a conversation object
 * @param {any} conv - Conversation to validate
 * @returns {boolean}
 */
export function isValidConversation(conv) {
  return (
    conv &&
    typeof conv.id === 'string' &&
    Array.isArray(conv.messages) &&
    conv.messages.every(isValidMessage) &&
    typeof conv.createdAt === 'number' &&
    typeof conv.updatedAt === 'number' &&
    conv.updatedAt >= conv.createdAt
  );
}

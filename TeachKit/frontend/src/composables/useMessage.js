import { ref } from 'vue';

/**
 * A composable for managing a temporary status message.
 *
 * @returns {object} An object containing:
 * - `message`: A ref holding the current message string.
 * - `showMessage`: A function to set the message, which will automatically clear after a specified duration.
 */
export function useMessage() {
  const message = ref('');
  let messageTimeout = null;

  const showMessage = (newMessage, duration = 3000) => {
    message.value = newMessage;
    if (messageTimeout) {
      clearTimeout(messageTimeout);
    }
    messageTimeout = setTimeout(() => {
      message.value = '';
    }, duration);
  };

  return { message, showMessage };
}
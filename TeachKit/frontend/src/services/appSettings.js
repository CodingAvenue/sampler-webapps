import apiClient from './api';

const appSettingsService = {
  /**
   * Fetches AI providers from the backend.
   * @returns {Promise<Array>} A promise that resolves with the list of AI providers.
   */
  async getAiProviders() {
    try {
      const response = await apiClient.get('/ai-providers/');
      return response.data;
    } catch (error) {
      console.error('Error fetching AI providers:', error);
      throw error;
    }
  },

  /**
   * Fetches details for a specific AI provider.
   * @param {string} providerId - The ID of the provider.
   * @returns {Promise<Object>} A promise that resolves with the provider details.
   */
  async getAiProviderDetails(providerId) {
    try {
      const response = await apiClient.get(`/ai-providers/${providerId}`);
      return response.data;
    } catch (error) {
      console.error(`Error fetching AI provider details for ${providerId}:`, error);
      throw error;
    }
  },

  /**
   * Sets a specific AI provider as the default.
   * @param {number} providerId - The ID of the provider to set as default.
   * @returns {Promise<Object>} A promise that resolves with the API response.
   */
  async setAiProviderAsDefault(providerId) {
    try {
      const response = await apiClient.post(`/ai-providers/${providerId}/set-default`);
      return response.data;
    } catch (error) {
      console.error(`Error setting provider ${providerId} as default:`, error);
      throw error;
    }
  },

  /**
   * Updates an AI provider.
   * @param {number} providerId - The ID of the provider to update.
   * @param {Object} providerData - The data to update the provider with.
   * @returns {Promise<Object>} A promise that resolves with the updated provider data.
   */
  async updateAiProvider(providerId, providerData) {
    try {
      const response = await apiClient.put(`/ai-providers/${providerId}`, providerData);
      return response.data;
    } catch (error) {
      console.error(`Error updating provider ${providerId}:`, error);
      throw error;
    }
  },
};

export default appSettingsService;
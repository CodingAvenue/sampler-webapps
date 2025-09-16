import apiClient from './api';
import meService from './me';

const auth = {
  async login(username, password) {
    try {
      const tokenResponse = await apiClient.post(`/auth/login`, {
        username: username,
        password: password
      });
      if (tokenResponse.data.access_token) {
        // Temporarily set the user with the token so the next API call is authenticated
        localStorage.setItem('user', JSON.stringify(tokenResponse.data));

        // Fetch the full user profile
        const userProfile = await meService.getMe();

        // Combine the token and user profile data
        const fullUserData = { ...userProfile, ...tokenResponse.data };

        // Store the complete user data object in localStorage
        localStorage.setItem('user', JSON.stringify(fullUserData));

        return fullUserData;
      }
      return tokenResponse.data;
    } catch (error) {
      // Ensure partial data is cleared on failure
      localStorage.removeItem('user');
      console.error('Login error:', error);
      throw error;
    }
  },

  logout() {
    localStorage.removeItem('user');
  },

  getCurrentUser() {
    const userStr = localStorage.getItem('user');
    if (!userStr) return null;
    try {
      return JSON.parse(userStr);
    } catch (e) {
      console.error('Error parsing user from localStorage', e);
      return null;
    }
  },

  async revalidateUser() {
    const localUser = this.getCurrentUser();
    if (!localUser?.access_token) return null;

    try {
      const userProfile = await meService.getMe();
      const fullUserData = { ...localUser, ...userProfile };
      localStorage.setItem('user', JSON.stringify(fullUserData));
      return fullUserData;
    } catch (error) {
      // This can happen if the token is expired or invalid
      this.logout();
      return null;
    }
  }
};

export default auth;

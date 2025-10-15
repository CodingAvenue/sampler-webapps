import apiClient from './api';

const groupsService = {
  async getMyGroups() {
    try {
      // This assumes an endpoint `/api/groups` that returns the groups for the logged-in user.
      const response = await apiClient.get('/groups');
      return response.data;
    } catch (error) {
      console.error('Error fetching user groups:', error);
      throw error;
    }
  },

  async getGroup(groupId) {
    try {
      const response = await apiClient.get(`/groups/${groupId}`);
      return response.data;
    } catch (error) {
      console.error(`Error fetching group ${groupId}:`, error);
      throw error;
    }
  },

  async createGroup(groupData) {
    try {
      const response = await apiClient.post('/groups', groupData);
      return response.data;
    } catch (error) {
      console.error('Error creating group:', error);
      throw error;
    }
  },

  async updateGroup(groupId, groupData) {
    await apiClient.put(`/groups/${groupId}`, groupData);
  },

  async deleteGroup(groupId) {
    try {
      await apiClient.delete(`/groups/${groupId}`);
    } catch (error) {
      console.error(`Error deleting group ${groupId}:`, error);
      throw error;
    }
  },
};

export default groupsService;
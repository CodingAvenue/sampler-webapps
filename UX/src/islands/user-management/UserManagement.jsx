import React, { useState, useEffect } from 'react';
import { API_BASE_URL } from '../../config';
import './UserManagement.css';

// A simple pencil icon SVG
const PencilIcon = () => (
  <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" fill="currentColor" viewBox="0 0 16 16" aria-hidden="true" focusable="false">
    <path d="M12.146.146a.5.5 0 0 1 .708 0l3 3a.5.5 0 0 1 0 .708l-10 10a.5.5 0 0 1-.168.11l-5 2a.5.5 0 0 1-.65-.65l2-5a.5.5 0 0 1 .11-.168l10-10zM11.207 2.5 13.5 4.793 14.793 3.5 12.5 1.207 11.207 2.5zm1.586 3L10.5 3.207 4 9.707V10h.5a.5.5 0 0 1 .5.5v.5h.5a.5.5 0 0 1 .5.5v.5h.293l6.5-6.5zm-9.761 5.175-.106.106-1.528 3.821 3.821-1.528.106-.106A.5.5 0 0 1 5 12.5V12h-.5a.5.5 0 0 1-.5-.5V11h-.5a.5.5 0 0 1-.468-.325z"/>
  </svg>
);

// A simple trash icon SVG
const TrashIcon = () => (
  <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" fill="currentColor" viewBox="0 0 16 16" aria-hidden="true" focusable="false">
    <path d="M5.5 5.5A.5.5 0 0 1 6 6v6a.5.5 0 0 1-1 0V6a.5.5 0 0 1 .5-.5m2.5 0a.5.5 0 0 1 .5.5v6a.5.5 0 0 1-1 0V6a.5.5 0 0 1 .5-.5m3 .5a.5.5 0 0 0-1 0v6a.5.5 0 0 0 1 0z"/>
    <path fillRule="evenodd" d="M14.5 3a1 1 0 0 1-1 1H13v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V4h-.5a1 1 0 0 1-1-1V2a1 1 0 0 1 1-1H6a1 1 0 0 1 1-1h2a1 1 0 0 1 1 1h3.5a1 1 0 0 1 1 1zM4.118 4 4 4.059V13a1 1 0 0 0 1 1h6a1 1 0 0 0 1-1V4.059L11.882 4zM2.5 3V2h11v1h-11z"/>
  </svg>
);

function UserManagement() {
  const [users, setUsers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [userToDelete, setUserToDelete] = useState(null);
  const [isEditModalOpen, setIsEditModalOpen] = useState(false);
  const [userToEdit, setUserToEdit] = useState(null);
  const [editFormData, setEditFormData] = useState({
    username: '', full_name: '', role: 'User', disabled: false,
  });
  const [usernameError, setUsernameError] = useState('');

  const fetchUsers = async () => {
    try {
      setLoading(true);
      const response = await fetch(`${API_BASE_URL}/api/users`, {
        method: 'GET',
        headers: { 'Accept': 'application/json' },
        credentials: 'include',
      });

      if (!response.ok) {
        throw new Error(`Failed to fetch users: ${response.status}`);
      }

      const data = await response.json();
      setUsers(data);
      setError(null); // Clear previous errors on a successful fetch
    } catch (err) {
      setError(err.message);
      console.error("Error fetching users:", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchUsers();
  }, []);

  const handleDeleteClick = (user) => {
    setUserToDelete(user);
    setIsModalOpen(true);
  };

  const handleCancelDelete = () => {
    setIsModalOpen(false);
    setUserToDelete(null);
  };

  const handleEditClick = (user) => {
    setUserToEdit(user);
    setEditFormData({
      id: user.id,
      username: user.username,
      full_name: user.full_name,
      role: user.role,
      disabled: user.disabled,
    });
    setUsernameError(''); // Reset validation error on open
    setIsEditModalOpen(true);
  };

  const handleCancelEdit = () => {
    setIsEditModalOpen(false);
    setUserToEdit(null);
  };

  const handleConfirmEdit = (e) => {
    e.preventDefault();
    if (usernameError) return; // Prevent submission if there's a validation error

    // The actual API call to update the user would go here.
    console.log('Confirmed edit for user:', editFormData);

    setIsEditModalOpen(false);
    setUserToEdit(null);
  };

  const handleUsernameChange = (e) => {
    const { value } = e.target;
    const validUsernameRegex = /^[a-zA-Z0-9_-]{0,20}$/;
    setEditFormData(prev => ({ ...prev, username: value }));
    if (!validUsernameRegex.test(value)) {
      setUsernameError('Use only letters, numbers, _, -. No spaces. Max 20 chars.');
    } else {
      setUsernameError('');
    }
  };

  const handleConfirmDelete = async () => {
    if (!userToDelete) return;

    try {
      const response = await fetch(`${API_BASE_URL}/api/users/${userToDelete.id}`, {
        method: 'DELETE',
        credentials: 'include',
      });

      if (response.status === 204) {
        alert('User deleted');
        fetchUsers(); // Reload table content
      } else {
        const errorData = await response.json().catch(() => null);
        const message = errorData?.detail || `Error: ${response.status} ${response.statusText}`;
        alert(`User deletion error: ${message}`);
        console.error('User deletion failed:', message);
      }
    } catch (err) {
      alert('User deletion error');
      console.error('Network or other error during user deletion:', err);
    } finally {
      setIsModalOpen(false);
      setUserToDelete(null);
    }
  };

  const handleEditFormChange = (e) => {
    const { name, value, type, checked } = e.target;
    setEditFormData(prev => ({
      ...prev,
      [name]: type === 'checkbox' ? checked : value,
    }));
  };

  if (loading) return <div role="status" aria-live="polite">Loading users...</div>;
  if (error) return <div role="alert">Error: {error}</div>;

  return (
    <>
      <div className="user-table-container">
      <table>
        <thead>
          <tr>
            <th>ID</th>
            <th>Role</th>
            <th>Username</th>
            <th>Email</th>
            <th>Full Name</th>
            <th>Disabled</th>
            <th>Actions</th>
          </tr>
        </thead>
        <tbody>
          {users.map((user) => (
            <tr key={user.id}>
              <td>{user.id}</td>
              <td>{user.role}</td>
              <td>{user.username}</td>
              <td>{user.email}</td>
              <td>{user.full_name}</td>
              <td>{user.disabled ? 'Yes' : 'No'}</td>
              <td>
                <button className="action-button" title="Edit" onClick={() => handleEditClick(user)}>
                  <PencilIcon />
                </button>
                <button
                  className="action-button action-button-delete"
                  title="Delete"
                  onClick={() => handleDeleteClick(user)}
                >
                  <TrashIcon />
                </button>
              </td>
            </tr>
          ))}
        </tbody>
        </table>
      </div>

      {isModalOpen && (
        <div className="modal-overlay" role="dialog" aria-modal="true" aria-labelledby="modal-title">
          <div className="modal-content">
            <h2 id="modal-title">Confirm Deletion</h2>
            <p>Are you sure you want to delete the user "<strong>{userToDelete?.username}</strong>"?</p>
            <div className="modal-actions">
              <button onClick={handleCancelDelete} className="modal-button cancel-button">Cancel</button>
              <button onClick={handleConfirmDelete} className="modal-button confirm-button">Yes</button>
            </div>
          </div>
        </div>
      )}

      {isEditModalOpen && (
        <div className="modal-overlay" role="dialog" aria-modal="true" aria-labelledby="edit-modal-title">
          <div className="modal-content">
            <h2 id="edit-modal-title">Edit User: {userToEdit?.username}</h2>
            <form onSubmit={handleConfirmEdit} className="edit-form">
              <div className="edit-form-field">
                <label htmlFor="full_name">Full Name</label>
                <input id="full_name" name="full_name" type="text" value={editFormData.full_name} onChange={handleEditFormChange} maxLength="50" />
              </div>

              <div className="edit-form-field">
                <label htmlFor="username">Username</label>
                <input id="username" name="username" type="text" value={editFormData.username} onChange={handleUsernameChange} maxLength="20" />
                {usernameError && <p className="validation-error" role="alert">{usernameError}</p>}
              </div>

              <div className="edit-form-field">
                <label htmlFor="role">Role</label>
                <select id="role" name="role" value={editFormData.role} onChange={handleEditFormChange}>
                  <option value="Super Admin">Super Admin</option>
                  <option value="Admin">Admin</option>
                  <option value="User">User</option>
                </select>
              </div>

              <div className="edit-form-field switch-container">
                <label>Disabled</label>
                <label className="switch-label">
                  <input
                    name="disabled"
                    type="checkbox"
                    className="switch-input"
                    checked={editFormData.disabled}
                    onChange={handleEditFormChange}
                  />
                  <span className="switch-slider"></span>
                </label>
              </div>

              <div className="modal-actions">
                <button type="button" onClick={handleCancelEdit} className="modal-button cancel-button">
                  Cancel
                </button>
                <button type="submit" className="modal-button confirm-button" disabled={!!usernameError}>
                  Confirm
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </>
  );
}

export default UserManagement;
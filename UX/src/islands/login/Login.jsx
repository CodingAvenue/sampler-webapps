import React, { useState } from 'react';
import './Login.css';
import { API_BASE_URL } from '../../config';
import { useUser, userActionTypes } from '../../context/UserContext';

function Login() {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState('');
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const { userDispatch } = useUser();

  const handleSubmit = async (event) => {
    event.preventDefault();
    setIsLoading(true);
    setError('');
    setIsLoggedIn(false);

    try {
      const response = await fetch(`${API_BASE_URL}/api/token`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ username, password }),
        credentials: 'include',
      });

      if (response.ok) {
        await response.json().catch(() => null); // Consume /token response body if any, ignore errors here.
        console.log('Token acquisition successful. Attempting to fetch user details...');

        let userPayload;

        try {
          const userDetailsResponse = await fetch(`${API_BASE_URL}/api/users/me`, {
            method: 'GET',
            headers: {
              'Accept': 'application/json',
            },
            credentials: 'include', // Essential for sending session cookies
          });

          if (userDetailsResponse.ok) {
            const userData = await userDetailsResponse.json();
            console.log('User details fetched successfully:', userData);
            userPayload = {
              username: userData.username,
              email: userData.email,
              full_name: userData.full_name,
              role: userData.role,
              id: userData.id,
            };
          } else {
            const errorText = await userDetailsResponse.text().catch(() => 'Could not read error response from /users/me.');
            console.error(`Failed to fetch user details (status: ${userDetailsResponse.status}): ${errorText}`);
            userPayload = { username: username, email: null, full_name: null, role: null, id: null };
          }
        } catch (fetchError) {
          console.error('Network or other error fetching user details:', fetchError);
          userPayload = { username: username, email: null, full_name: null, role: null, id: null };
        }

        setIsLoggedIn(true); // For any brief UI feedback before redirect
        userDispatch({ type: userActionTypes.LOGIN_SUCCESS, payload: userPayload });

        window.location.href = '/welcome';
      } else {
        const errorData = await response.json().catch(() => ({ message: 'Login failed. Please try again.' }));
        setError(errorData.message || `Error: ${response.status} ${response.statusText}`);
        console.error('Login failed:', errorData);
      }
    } catch (err) {
      console.error('Network or other error during login:', err);
      setError('An unexpected error occurred. Please check your connection and try again.');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="login-container">
      <h2>Login</h2>
      <div>
        <input
          type="text"
          placeholder="Username" // Hint for the user
          className="login-input"
          value={username}
          onChange={(e) => setUsername(e.target.value)}
          aria-label="Username" // For accessibility as there's no visible label
        />
      </div>
      <div>
        <input
          type="password"
          placeholder="Password" // Hint for the user
          className="login-input"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          aria-label="Password" // For accessibility
        />
      </div>
      {error && <p className="login-error" role="alert">{error}</p>}
      {isLoggedIn && <p className="login-success">Login Successful!</p>}
      <button type="submit" className="login-button" disabled={isLoading}>
        {isLoading ? 'Logging in...' : 'Login'}
      </button>
    </form>
  );
}

export default Login;
import React, { useState } from 'react';
import './Login.css';

function Login() {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState('');
  const [isLoggedIn, setIsLoggedIn] = useState(false);

  const handleSubmit = async (event) => {
    event.preventDefault();
    setIsLoading(true);
    setError('');
    setIsLoggedIn(false);

    try {
      const response = await fetch('http://localhost:8080/token', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ username, password }),
        credentials: 'include',
      });

      if (response.ok) {
        const data = await response.json();
        console.log('Login successful:', data);
        setIsLoggedIn(true); // State update for potential brief UI feedback
        // Navigate to the welcome.astro page on successful login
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
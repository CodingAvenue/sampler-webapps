import React from 'react';
import './Header.css'; // Import the dedicated CSS file

const displayName = 'User'; // Placeholder for the user's display name. Replace with actual user data as needed.

function WelcomeHeader() {
  const handleLogout = async () => {
    try {
      // Attempt to call a backend logout endpoint.
      // This endpoint should be responsible for clearing the HttpOnly session cookie.
      const response = await fetch('http://localhost:8080/logout', { // Adjust if your logout URL is different
        method: 'POST',
        credentials: 'include', // Important for operations involving cookies
      });

      if (response.ok) {
        console.log('Logout successful on server.');
      } else {
        // Log error but still proceed with client-side redirection
        console.error('Server logout failed:', response.status, await response.text().catch(() => ''));
      }
    } catch (error) {
      console.error('Error during logout fetch operation:', error);
    } finally {
      // Redirect to the login page (or home page) regardless of server logout success.
      // Assuming your login page is at the root '/'. Adjust if it's different (e.g., '/login').
      window.location.href = '/';
    }
  };

  return (
    <header className="header-bar"> {/* These class names will be styled by Welcome.astro */}
      <div className="header-content">
        <span className="username">{displayName}</span>
        <button onClick={handleLogout} className="logout-button">Logout</button>
      </div>
    </header>
  );
}

export default WelcomeHeader;
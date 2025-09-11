import React, { useState, useEffect, useRef } from 'react';
import './Header.css';
import { API_BASE_URL } from '../../config';
import { useUser, userActionTypes } from '../../context/UserContext';


function WelcomeHeader() {
  const [isMenuOpen, setIsMenuOpen] = useState(false);
  const menuRef = useRef(null);
  const { userState, userDispatch } = useUser();
  const displayName = userState.username || 'User';

  const handleLogout = async () => {
    setIsMenuOpen(false);

    try {
      const response = await fetch(`${API_BASE_URL}/api/logout`, {
        method: 'POST',
        credentials: 'include',
      });

      if (response.ok) {
        console.log('Logout successful on server.');
      } else {
        console.error('Server logout failed:', response.status, await response.text().catch(() => ''));
      }
    } catch (error) {
      console.error('Error during logout fetch operation:', error);
    } finally {
      userDispatch({ type: userActionTypes.LOGOUT });
      window.location.href = '/';
    }
  };

  const toggleMenu = () => {
    setIsMenuOpen(prev => !prev);
  };

  useEffect(() => {
    const handleClickOutside = (event) => {
      if (menuRef.current && !menuRef.current.contains(event.target)) {
        setIsMenuOpen(false);
      }
    };

    if (isMenuOpen) {
      document.addEventListener('mousedown', handleClickOutside);
    } else {
      document.removeEventListener('mousedown', handleClickOutside);
    }

    return () => {
      document.removeEventListener('mousedown', handleClickOutside);
    };
  }, [isMenuOpen]);

  const handleHome = () => {
    console.log('Home clicked');
    setIsMenuOpen(false);
    window.location.href = '/welcome'
  };

  const handleUserManagement = () => {
    console.log('User Management clicked');
    setIsMenuOpen(false);
    window.location.href = '/user_management'
  };

  const handleSettings = () => {
    console.log('Settings clicked');
    setIsMenuOpen(false);
  };

  return (
    <header className="header-bar">
      <div className="header-content">
        <div className="burger-menu-container" ref={menuRef}>
          <button
            onClick={toggleMenu}
            className="burger-menu-button"
            aria-label="Toggle menu"
            aria-expanded={isMenuOpen}
            aria-controls="dropdown-menu-list"
            type="button"
          >
            <span></span>
            <span></span>
            <span></span>
          </button>
          {isMenuOpen && (
            <nav className="dropdown-menu" id="dropdown-menu-list" aria-label="Main menu">
              <ul>
                <li><button onClick={handleHome} className="dropdown-item">Home</button></li>
                <li><button onClick={handleUserManagement} className="dropdown-item">User Management</button></li>
                <li className="dropdown-separator" role="separator"><hr /></li>
                <li><button onClick={handleSettings} className="dropdown-item">Settings</button></li>
                <li><button onClick={handleLogout} className="dropdown-item">Logout</button></li>
              </ul>
            </nav>
          )}
        </div>
        <span className="username">{displayName}</span>
      </div>
    </header>
  );
}

export default WelcomeHeader;
import React, { createContext, useContext, useReducer, useEffect } from 'react';

// Define the initial state.
// Attempt to load from localStorage to persist UI state across page refreshes.
// Note: HttpOnly cookie is the primary source of truth for authentication.
// This client-side state is mainly for UI convenience.
const getInitialState = () => {
  try {
    const storedUser = localStorage.getItem('currentUserState');
    if (storedUser) {
      const { username, email, isLoggedIn, full_name, role, id } = JSON.parse(storedUser);
      // Basic check to ensure we have some data.
      // A more robust check might involve verifying with the backend if the session is still valid.
      if (isLoggedIn && username) {
        return { isLoggedIn: true, username, email, full_name, role, id };
      }
    }
  } catch (error) {
    // Silently ignore errors from parsing localStorage.
    // This is expected if localStorage is empty, malformed, or cleared.
  }
  return {
    isLoggedIn: false,
    username: null,
    email: null,
    full_name: null,
    role: null,
    id: null,
  };
};

const UserContext = createContext();

export const userActionTypes = {
  LOGIN_SUCCESS: 'LOGIN_SUCCESS',
  LOGOUT: 'LOGOUT',
  // SET_USER could be used if you fetch user data separately after initial load
};

const userReducer = (state, action) => {
  switch (action.type) {
    case userActionTypes.LOGIN_SUCCESS:
      return {
        ...state,
        isLoggedIn: true,
        username: action.payload.username,
        email: action.payload.email,
        full_name: action.payload.full_name,
        role: action.payload.role,
        id: action.payload.id,
      };
    case userActionTypes.LOGOUT:
      return {
        ...state,
        isLoggedIn: false,
        username: null,
        email: null,
        full_name: null,
        role: null,
        id: null,
      };
    default:
      throw new Error(`Unhandled action type: ${action.type}`);
  }
};

export const UserProvider = ({ children }) => {
  const [userState, userDispatch] = useReducer(userReducer, getInitialState());

  // Persist user state to localStorage for UI convenience
  useEffect(() => {
    localStorage.setItem('currentUserState', JSON.stringify(userState));
  }, [userState]);

  return <UserContext.Provider value={{ userState, userDispatch }}>{children}</UserContext.Provider>;
};

export const useUser = () => {
  const context = useContext(UserContext);
  if (context === undefined) {
    throw new Error('useUser must be used within a UserProvider');
  }
  return context;
};
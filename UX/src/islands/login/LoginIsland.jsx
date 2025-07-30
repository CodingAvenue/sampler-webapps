import React from 'react';
import { UserProvider } from '../../context/UserContext';
import Login from './Login';

function LoginIsland(props) {
  return (
    <UserProvider>
      <Login {...props} />
    </UserProvider>
  );
}

export default LoginIsland;
import React from 'react';
import { UserProvider } from '../../context/UserContext';
import Header from './Header.jsx';

function HeaderIsland(props) {
  return (
    <UserProvider>
      <Header {...props} />
    </UserProvider>
  );
}

export default HeaderIsland;
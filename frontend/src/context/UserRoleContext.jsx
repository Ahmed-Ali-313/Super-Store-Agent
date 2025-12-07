import React, { createContext, useState, useContext } from 'react';

const UserRoleContext = createContext(null);

export const UserRoleProvider = ({ children }) => {
  const [userRole, setUserRole] = useState('unselected'); // 'unselected', 'customer', 'admin'

  return (
    <UserRoleContext.Provider value={{ userRole, setUserRole }}>
      {children}
    </UserRoleContext.Provider>
  );
};

export const useUserRole = () => {
  const context = useContext(UserRoleContext);
  if (!context) {
    throw new Error('useUserRole must be used within a UserRoleProvider');
  }
  return context;
};

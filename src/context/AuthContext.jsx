
import React, { createContext, useContext, useEffect, useState } from 'react';

import { setActiveRole } from '../services/api';

const AuthContext = createContext(null);

const VALID_ROLES = [
  'Admin',
  'Business Analyst',
  'Manager',
  'Viewer',
];

const ROLE_PERMISSIONS = {
  Admin: [
    'dashboard',
    'upload',
    'cleaning',
    'analytics',
    'visualization',
    'ml',
    'reports',
    'settings',
    'manage_users',
    'manage_datasets',
  ],

  'Business Analyst': [
    'dashboard',
    'upload',
    'cleaning',
    'analytics',
    'visualization',
    'ml',
    'reports',
  ],

  Manager: [
    'dashboard',
    'analytics',
    'visualization',
    'reports',
  ],

  Viewer: [
    'dashboard',
    'reports',
  ],
};

export function AuthProvider({ children }) {
  const [user, setUser] = useState({
    name: 'Demo User',
    role: 'Business Analyst',
  });

  useEffect(() => {
    setActiveRole(user?.role || null);
  }, [user?.role]);

  const login = (name, role) => {
    if (!VALID_ROLES.includes(role)) {
      throw new Error('Invalid user role.');
    }

    setUser({ name, role });
  };

  const logout = () => {
    setUser(null);
  };

  const hasPermission = (permission) => {
    if (!user) return false;

    return (
      ROLE_PERMISSIONS[user.role]?.includes(permission) || false
    );
  };

  const changeRole = (role) => {
    if (!VALID_ROLES.includes(role)) {
      throw new Error('Invalid user role.');
    }

    setUser((previous) =>
      previous ? { ...previous, role } : previous
    );
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        role: user?.role || null,
        login,
        logout,
        changeRole,
        hasPermission,
        availableRoles: VALID_ROLES,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);

  if (!context) {
    throw new Error(
      'useAuth must be used inside AuthProvider.'
    );
  }

  return context;
}

import React, {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
} from 'react';

import {
  clearToken,
  getJson,
  getToken,
  postJson,
  setToken,
  setUnauthorizedHandler,
} from '../services/api';

const AuthContext = createContext(null);

// The API returns the account, its role and its permission list; the app only
// ever shows what those permissions allow.
function toUser(payload) {
  const account = payload.user || {};

  return {
    username: account.username || '',
    fullName: account.full_name || account.username || '',
    email: account.email || '',
    role: account.role || payload.role || '',
    permissions: account.permissions || payload.permissions || [],
  };
}

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(Boolean(getToken()));
  const [error, setError] = useState('');

  // Restore a session on page load, and sign out when the API says the token
  // is gone (expired, signed out elsewhere, password changed).
  useEffect(() => {
    setUnauthorizedHandler(() => setUser(null));

    if (!getToken()) {
      setLoading(false);
      return undefined;
    }

    let active = true;

    getJson('/api/auth/me')
      .then((payload) => {
        if (active) setUser(toUser(payload));
      })
      .catch(() => {
        clearToken();
        if (active) setUser(null);
      })
      .finally(() => {
        if (active) setLoading(false);
      });

    return () => {
      active = false;
    };
  }, []);

  const login = useCallback(async (username, password) => {
    setError('');
    const payload = await postJson('/api/auth/login', { username, password });
    setToken(payload.access_token);
    const nextUser = toUser(payload);
    setUser(nextUser);
    return nextUser;
  }, []);

  const logout = useCallback(async () => {
    try {
      if (getToken()) await postJson('/api/auth/logout', {});
    } catch (err) {
      // The token is cleared either way.
    }
    clearToken();
    setUser(null);
  }, []);

  const changePassword = useCallback(
    (currentPassword, newPassword) =>
      postJson('/api/auth/password', {
        current_password: currentPassword,
        new_password: newPassword,
      }),
    []
  );

  const hasPermission = useCallback(
    (permission) => Boolean(user && user.permissions.includes(permission)),
    [user]
  );

  const value = useMemo(
    () => ({
      user,
      role: user ? user.role : null,
      permissions: user ? user.permissions : [],
      loading,
      error,
      login,
      logout,
      changePassword,
      hasPermission,
      setError,
    }),
    [user, loading, error, login, logout, changePassword, hasPermission]
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const context = useContext(AuthContext);

  if (!context) {
    throw new Error('useAuth must be used inside AuthProvider.');
  }

  return context;
}

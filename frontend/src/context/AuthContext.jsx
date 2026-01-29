import React, { createContext, useContext, useState, useEffect } from 'react';
import { callAuthApi } from '../api';

const AuthContext = createContext(null);

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    // Check for existing token on load
    const token = localStorage.getItem('token');
    const storedUser = localStorage.getItem('user');
    
    if (token && storedUser) {
        // Optimistically set user
        setUser(JSON.parse(storedUser));
        
        // Verify token validity
        callAuthApi('/api/auth/validate?token=' + token, 'GET')
            .then(data => {
                if (!data.valid) {
                    logout();
                }
            })
            .catch(() => {
                logout();
            })
            .finally(() => setLoading(false));
    } else {
        setLoading(false);
    }
  }, []);

  const login = async (identifier, password) => {
    try {
      const response = await callAuthApi('/api/auth/login', 'POST', { identifier, password });
      if (response.success) {
        const userData = {
            id: response.user_id,
            name: response.name,
            email: response.email,
            role: response.role
        };
        localStorage.setItem('token', response.token);
        localStorage.setItem('user', JSON.stringify(userData));
        setUser(userData);
        return { success: true };
      }
      return { success: false, message: response.message || 'Login failed' };
    } catch (error) {
      console.error('Login error:', error);
      return { success: false, message: error.message || 'An error occurred during login' };
    }
  };

  const register = async (name, password, role, email = null) => {
    try {
      const payload = { name, password, role };
      if (email) {
        payload.email = email;
      }
      const response = await callAuthApi('/api/auth/register', 'POST', payload);
      if (response.success) {
         const userData = {
            id: response.user_id,
            name: response.name,
            email: response.email,
            role: response.role
        };
        localStorage.setItem('token', response.token);
        localStorage.setItem('user', JSON.stringify(userData));
        setUser(userData);
        return { success: true };
      }
      return { success: false, message: response.message || 'Registration failed' };
    } catch (error) {
        console.error('Register error:', error);
        return { success: false, message: error.message || 'An error occurred during registration' };
    }
  };

  const logout = () => {
    localStorage.removeItem('token');
    localStorage.removeItem('user');
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{ user, login, register, logout, loading }}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => useContext(AuthContext);

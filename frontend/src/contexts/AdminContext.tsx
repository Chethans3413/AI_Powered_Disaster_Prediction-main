import React, { createContext, useContext, useState, useEffect, ReactNode } from 'react';

interface AdminContextType {
  isAdmin: boolean;
  adminUsername: string | null;
  adminEmail: string | null;
  adminToken: string | null;
  login: (token: string, username: string, email: string) => void;
  logout: () => void;
  getToken: () => string | null;
}

const AdminContext = createContext<AdminContextType | undefined>(undefined);

export const AdminProvider: React.FC<{ children: ReactNode }> = ({ children }) => {
  const [isAdmin, setIsAdmin] = useState(false);
  const [adminUsername, setAdminUsername] = useState<string | null>(null);
  const [adminEmail, setAdminEmail] = useState<string | null>(null);
  const [adminToken, setAdminToken] = useState<string | null>(null);

  useEffect(() => {
    // Check for existing admin session on mount
    const token = localStorage.getItem('admin_token');
    const username = localStorage.getItem('admin_username');
    const email = localStorage.getItem('admin_email');

    if (token && username) {
      setIsAdmin(true);
      setAdminUsername(username);
      setAdminEmail(email);
      setAdminToken(token);
    }
  }, []);

  const login = (token: string, username: string, email: string) => {
    localStorage.setItem('admin_token', token);
    localStorage.setItem('admin_username', username);
    localStorage.setItem('admin_email', email || '');
    setIsAdmin(true);
    setAdminUsername(username);
    setAdminEmail(email);
    setAdminToken(token);
  };

  const logout = () => {
    localStorage.removeItem('admin_token');
    localStorage.removeItem('admin_username');
    localStorage.removeItem('admin_email');
    setIsAdmin(false);
    setAdminUsername(null);
    setAdminEmail(null);
    setAdminToken(null);
  };

  const getToken = () => {
    return adminToken || localStorage.getItem('admin_token');
  };

  return (
    <AdminContext.Provider value={{ isAdmin, adminUsername, adminEmail, adminToken, login, logout, getToken }}>
      {children}
    </AdminContext.Provider>
  );
};

export const useAdmin = () => {
  const context = useContext(AdminContext);
  if (context === undefined) {
    throw new Error('useAdmin must be used within an AdminProvider');
  }
  return context;
};

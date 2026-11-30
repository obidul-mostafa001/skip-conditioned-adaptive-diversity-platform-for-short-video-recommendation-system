import React, { createContext, useContext, useEffect, useState } from "react";
import { getStoredToken } from "../services/api";
import { fetchCurrentUser, loginUser, logoutUser, registerUser } from "../services/auth";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const token = getStoredToken();
    if (!token) {
      setLoading(false);
      return;
    }
    fetchCurrentUser()
      .then((u) => setUser(u))
      .catch(() => logoutUser())
      .finally(() => setLoading(false));
  }, []);

  const login = async (credentials) => {
    const u = await loginUser(credentials);
    setUser(u);
    return u;
  };

  const register = async (payload) => {
    const u = await registerUser(payload);
    setUser(u);
    return u;
  };

  const logout = () => {
    logoutUser();
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{ user, loading, login, register, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  return useContext(AuthContext);
}

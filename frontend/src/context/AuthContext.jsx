import { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react";
import { useLocation } from "react-router-dom";
import {
  adminLogin,
  getCurrentUser,
  logoutRequest,
  studentLogin,
} from "../services/api.js";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const location = useLocation();
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  const refreshUser = useCallback(async () => {
    try {
      const result = await getCurrentUser();
      setUser(result.data.user);
    } catch (error) {
      if (error.status !== 401) throw error;
      setUser(null);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    let active = true;
    const expireSession = () => setUser(null);
    window.addEventListener("auth:expired", expireSession);
    const protectedRoute =
      location.pathname.startsWith("/student") ||
      location.pathname === "/admin" ||
      location.pathname.startsWith("/admin/");
    if (!protectedRoute) {
      setLoading(false);
      return () => {
        active = false;
        window.removeEventListener("auth:expired", expireSession);
      };
    }
    getCurrentUser()
      .then((result) => {
        if (active) setUser(result.data.user);
      })
      .catch((error) => {
        if (active && error.status === 0) setUser(null);
        else if (active && error.status === 401) setUser(null);
        else if (active) setUser(null);
      })
      .finally(() => {
        if (active) setLoading(false);
      });

    return () => {
      active = false;
      window.removeEventListener("auth:expired", expireSession);
    };
  }, [location.pathname]);

  const signIn = useCallback(async (email, password, role) => {
    const signInRequest = role === "admin" ? adminLogin : studentLogin;
    const result = await signInRequest({ email, password });
    setUser(result.data.user);
    return result.data.user;
  }, []);

  const signOut = useCallback(async () => {
    try {
      await logoutRequest();
    } finally {
      setUser(null);
    }
  }, []);

  const value = useMemo(
    () => ({ user, loading, signIn, signOut, refreshUser }),
    [user, loading, signIn, signOut, refreshUser],
  );
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) throw new Error("useAuth must be used within AuthProvider.");
  return context;
}

import { createContext, useContext, useState } from "react";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [token, setToken] = useState(() => localStorage.getItem("smartfix_token"));
  const [user, setUser] = useState(() => {
    const raw = localStorage.getItem("smartfix_user");
    return raw ? JSON.parse(raw) : null;
  });

  const loginUser = (accessToken, userProfile) => {
    localStorage.setItem("smartfix_token", accessToken);
    localStorage.setItem("smartfix_user", JSON.stringify(userProfile));
    setToken(accessToken);
    setUser(userProfile);
  };

  const logoutUser = () => {
    localStorage.removeItem("smartfix_token");
    localStorage.removeItem("smartfix_user");
    setToken(null);
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{ token, user, isAuthenticated: !!token, loginUser, logoutUser }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  return useContext(AuthContext);
}

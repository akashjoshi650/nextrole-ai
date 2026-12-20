import { createContext, useContext } from "react";

// Who is logged in (or null), plus login/logout. Provided by <AuthProvider>.
export const AuthContext = createContext(null);

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error("useAuth must be used inside <AuthProvider>");
  }
  return context;
}

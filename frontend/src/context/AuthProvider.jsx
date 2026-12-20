import { useEffect, useState } from "react";
import { AuthContext } from "./AuthContext";
import { loadFromStorage, saveToStorage } from "./storage";
import { loginRequest, signupRequest } from "../api/auth";

const STORAGE_KEY = "nextrole.auth";

// The saved session, or null if there is none or its token has expired.
function loadSession() {
  const saved = loadFromStorage(STORAGE_KEY, null);
  if (!saved?.token || !saved.expiresAt || saved.expiresAt <= Date.now()) {
    localStorage.removeItem(STORAGE_KEY);
    return null;
  }
  return saved;
}

// Keeps the logged-in user (and their JWT) in localStorage so a page refresh
// doesn't log you out. `user` = { username, id, role, token, expiresAt } or null.
function AuthProvider({ children }) {
  const [user, setUser] = useState(loadSession);

  function logout() {
    localStorage.removeItem(STORAGE_KEY);
    setUser(null);
  }

  // Log out automatically the moment the token expires, even if the tab
  // stays open. Without this you'd look logged in, but every API call would
  // fail with 401 once the server starts checking tokens.
  useEffect(() => {
    if (!user) return;
    const timer = setTimeout(logout, user.expiresAt - Date.now());
    return () => clearTimeout(timer); // cancel if the user logs out/in first
  }, [user]);

  // `method` is "username" | "phone"; `identifier` is what was typed
  // (e.g. "akki" or "+919876543210"). Throws if the login fails, so the
  // login page can show the server's message.
  async function login(identifier, password, method) {
    const loggedInUser = await loginRequest(identifier, password, method);
    saveToStorage(STORAGE_KEY, loggedInUser);
    setUser(loggedInUser);
  }

  return (
    // signup = signupRequest: it creates the account on the server but does NOT
    // log you in (the API returns no token), so the signup page sends you to
    // /login afterwards. It throws on failure, e.g. "Username already exists".
    <AuthContext.Provider value={{ user, login, signup: signupRequest, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export default AuthProvider;

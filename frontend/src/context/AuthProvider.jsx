import { useState } from "react";
import { AuthContext } from "./AuthContext";
import { loadFromStorage, saveToStorage } from "./storage";
import { loginRequest, signupRequest } from "../api/auth";

const STORAGE_KEY = "nextrole.auth";

// Keeps the logged-in user in localStorage so a page refresh doesn't log you out.
function AuthProvider({ children }) {
  const [user, setUser] = useState(() => loadFromStorage(STORAGE_KEY, null));

  function startSession(loggedInUser) {
    saveToStorage(STORAGE_KEY, loggedInUser);
    setUser(loggedInUser);
  }

  // `identifier` is a username or a full phone number (e.g. "+919876543210").
  // Throws if the login fails, so the login page can show the error message.
  async function login(identifier, password) {
    startSession(await loginRequest(identifier, password));
  }

  function logout() {
    localStorage.removeItem(STORAGE_KEY);
    setUser(null);
  }

  return (
    // signup = signupRequest: it creates the account on the server but does NOT
    // log you in (the API returns no token yet), so the signup page sends you
    // to /login afterwards. It throws on failure, e.g. "Username already exists".
    <AuthContext.Provider value={{ user, login, signup: signupRequest, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export default AuthProvider;

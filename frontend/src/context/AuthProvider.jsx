import { useCallback, useEffect, useState } from "react";
import { AuthContext } from "./AuthContext";
import { fetchCurrentUser, loginRequest, logoutRequest, signupRequest } from "../api/auth";

// The old version kept the JWT here. Remove any leftover copy: a token sitting
// in localStorage is exactly what we switched to cookies to avoid.
localStorage.removeItem("nextrole.auth");

// Who is logged in. The real proof is the httpOnly cookie, which only the
// browser and server can see, so on page load we ask the server (/user/me).
//
// `user` is:
//   undefined -> still asking the server (show a loading state, don't redirect yet)
//   null      -> not logged in
//   { username, id, role, expiresAt } -> logged in
function AuthProvider({ children }) {
  const [user, setUser] = useState(undefined);

  // On first load: am I logged in? (Cookie survives a refresh; React state doesn't.)
  useEffect(() => {
    let cancelled = false; // ignore the answer if this component unmounted meanwhile
    fetchCurrentUser()
      .then((me) => !cancelled && setUser(me))
      .catch(() => !cancelled && setUser(null)); // server down -> treat as logged out
    return () => {
      cancelled = true;
    };
  }, []);

  const logout = useCallback(async () => {
    setUser(null); // update the UI straight away
    try {
      await logoutRequest(); // server deletes the cookie
    } catch {
      // Server unreachable: the cookie expires on its own (max_age).
    }
  }, []);

  // Log out the moment the session expires, even if the tab stays open.
  useEffect(() => {
    if (!user) return;
    const timer = setTimeout(logout, user.expiresAt - Date.now());
    return () => clearTimeout(timer); // cancel if the user logs out/in first
  }, [user, logout]);

  // `method` is "username" | "phone"; `identifier` is what was typed.
  // Throws if the login fails, so the login page can show the server's message.
  async function login(identifier, password, method) {
    setUser(await loginRequest(identifier, password, method));
  }

  return (
    // signup = signupRequest: creates the account but does NOT log you in,
    // so the signup page sends you to /login afterwards.
    <AuthContext.Provider value={{ user, login, signup: signupRequest, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export default AuthProvider;

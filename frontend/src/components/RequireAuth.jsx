import { Navigate, Outlet, useLocation } from "react-router";
import { useAuth } from "../context/AuthContext";
import Navbar from "./Navbar/Navbar";

// Wraps every page that needs a logged-in user.
// Still checking  -> show a small loading screen (don't redirect too early,
//                    or a logged-in user would flash to /login on every refresh).
// Logged out      -> redirect to /login, remembering where you were trying to go.
// Logged in       -> show the navbar and the matched page (<Outlet />).
function RequireAuth() {
  const { user } = useAuth();
  const location = useLocation();

  if (user === undefined) {
    return (
      <main className="flex min-h-screen items-center justify-center bg-[#f5f7fb] text-sm text-slate-500">
        Loading…
      </main>
    );
  }

  if (!user) {
    return <Navigate to="/login" replace state={{ from: location.pathname }} />;
  }

  return (
    <>
      <Navbar />
      <Outlet />
    </>
  );
}

export default RequireAuth;

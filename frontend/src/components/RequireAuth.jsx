import { Navigate, Outlet, useLocation } from "react-router";
import { useAuth } from "../context/AuthContext";
import Navbar from "./Navbar/Navbar";

// Wraps every page that needs a logged-in user.
// Logged out -> redirect to /login, remembering where you were trying to go.
// Logged in  -> show the navbar and the matched page (<Outlet />).
function RequireAuth() {
  const { user } = useAuth();
  const location = useLocation();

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

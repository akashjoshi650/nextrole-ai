import { Route, Routes } from "react-router";
import "./App.css";
import Main from "./components/Main/Main";
import RequireAuth from "./components/RequireAuth";
import LoginPage from "./components/Main/pages/LoginPage";
import SignupPage from "./components/Main/pages/SignupPage";
import SavedPage from "./components/Main/pages/SavedPage";
import ProfilePage from "./components/Main/pages/ProfilePage";
import NotFoundPage from "./components/Main/pages/NotFoundPage";
function App() {
  return (
    <Routes>
      {/* Public: anyone can see the login and signup pages */}
      <Route path="/login" element={<LoginPage />} />
      <Route path="/signup" element={<SignupPage />} />

      {/* Protected: everything inside needs a logged-in user.
          RequireAuth also renders the Navbar above each page. */}
      <Route element={<RequireAuth />}>
        <Route path="/" element={<Main />} />
        <Route path="/saved" element={<SavedPage />} />
        <Route path="/profile" element={<ProfilePage />} />
        {/* Any URL that didn't match above shows the 404 page */}
        <Route path="*" element={<NotFoundPage />} />
      </Route>
    </Routes>
  );
}

export default App;

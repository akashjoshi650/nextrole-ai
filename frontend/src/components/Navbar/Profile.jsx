import { Link } from "react-router";
import { getInitials, useProfile } from "../../context/ProfileContext";
import { useAuth } from "../../context/AuthContext";
import Icon from "../Icon";

function Profile() {
  const { profile, photoUrl } = useProfile();
  const { user, logout } = useAuth();
  // Until the profile has loaded, show the username.
  const name = profile?.name ?? user?.username ?? "";

  return (
    <div className="flex flex-row items-center gap-3 md:gap-4">
      <Link to="/profile" className="flex flex-row items-center gap-2 md:gap-3">
        {photoUrl ? (
          <img
            src={photoUrl}
            alt=""
            className="h-9 w-9 rounded-full object-cover md:h-10 md:w-10"
          />
        ) : (
          <span className="flex h-9 w-9 items-center justify-center rounded-full bg-slate-600 text-sm font-semibold text-white md:h-10 md:w-10">
            {getInitials(name)}
          </span>
        )}
        <span className="hidden max-w-40 truncate text-[15px] text-slate-700 sm:inline">
          {name}
        </span>
        <Icon name="chevronDown" className="h-4 w-4 text-slate-500" />
      </Link>

      {/* Logging out clears the user, so RequireAuth sends you to /login */}
      <button
        type="button"
        onClick={logout}
        title="Log out"
        aria-label="Log out"
        className="rounded-lg p-2 text-slate-500 transition hover:bg-slate-100 hover:text-red-600"
      >
        <Icon name="logOut" className="h-5 w-5" />
      </button>
    </div>
  );
}

export default Profile;

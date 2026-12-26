# Authentication

**Status:** 🟡 Real signup + login, JWT in httpOnly cookie, `/user/me` works; admin endpoints to do
**Started:** 2026-12-20 · **Last updated:** 2026-12-20
**Files:** `frontend/src/components/Main/pages/LoginPage.jsx`, `frontend/src/components/Main/pages/SignupPage.jsx`, `frontend/src/components/auth/` (`AuthCard`, `PhoneInput`, `phone.js`, `formStyles.js`), `frontend/src/data/countries.js`, `frontend/src/components/RequireAuth.jsx`, `frontend/src/context/AuthContext.js`, `frontend/src/context/AuthProvider.jsx`, `frontend/src/api/auth.js`, `frontend/src/components/Navbar/Profile.jsx`, `frontend/src/App.jsx`

## Why
Each user gets their own profile and saved jobs. Right now there's one hard-coded user ("Akki").

## Done
- [x] 2026-12-20: Login page at `/login` (username + password, loading state, error message). Same look as the 404 page.
- [x] 2026-12-20: Shared auth state with Context (`useAuth()` → `user`, `login`, `logout`). Kept in `localStorage` (key `nextrole.auth`) so a refresh doesn't log you out.
- [x] 2026-12-20: Protected routes: `/`, `/saved`, `/profile` and the 404 page are wrapped in `<RequireAuth>`. Logged out → redirect to `/login`. After login you go back to the page you tried to open.
- [x] 2026-12-20: Visiting `/login` while logged in redirects to Home.
- [x] 2026-12-20: Log out button in the navbar (new `logOut` icon).
- [x] 2026-12-20: Demo account in the mock (`akki` / `password123`, phone `+91 9876543210`). Wrong details show one generic error, so nobody can tell which accounts exist.
- [x] 2026-12-20: Log in with **username or phone number** (segmented switch). Phone mode has a country code dropdown (`frontend/src/data/countries.js`), keeps digits only, and sends one international-format string (E.164, e.g. `+919876543210`) to `login(identifier, password)`.
- [x] 2026-12-20: Signup page at `/signup`: first name, last name, username, email, phone (with country dropdown), password + confirm. Fields match the `users` table. Errors show under each field and clear as you type. Usernames are lowercased; email is lowercased and trimmed. After signup you're logged in automatically. Links between login and signup.
- [x] 2026-12-20: Signup tweaks: last name is optional (labelled "(optional)"). Confirm password is checked **live while typing**: red "Password and confirm password don't match." or green "Passwords match.", and submitting with it empty or different is blocked.
- [x] 2026-12-20: Mock signup saves accounts in localStorage (`nextrole.mockUsers`) so you can log in with them; rejects a taken username, email or phone.
- [x] 2026-12-20: Shared auth components in `components/auth/`: `AuthCard` (page layout), `PhoneInput` (country code + number), `phone.js` helpers (`toE164`), `formStyles.js`.
- [x] 2026-12-20: **Signup hooked to the real API.** `signupRequest` sends `PUT /user/create_user` to `user_api` (base URL in `frontend/src/api/config.js`, override with `VITE_USER_API_URL`). camelCase → snake_case. FastAPI errors (400 string or 422 list) become one readable message (`readApiError`). After signup you go to `/login` with a green "Account created" message and the username filled in (no auto-login: the API returns no token yet).
- [x] 2026-12-20: `user_api` security: signup no longer accepts `role` (server always sets `"member"`), `last_name` optional, duplicate checks for email and phone (not just username). CORS allows only `CORS_ORIGINS` from `user_api/.env` (default `http://localhost:5173`).
- [x] 2026-12-20: **Real login.** `POST /user/token` in `user_api` looks the user up by `username` or `phone` (`method` field), checks the password with bcrypt, and returns a JWT (`sub`, `id`, `role`, `exp`). Expiry from `ACCESS_TOKEN_EXPIRE_MINUTES`, key from `SECRET_KEY` in `.env`. Unknown method or user → same 400 "Incorrect username or password".
- [x] 2026-12-20: Frontend `loginRequest` calls it and stores `{ username, id, role, token, expiresAt }` (payload decoded for display only, never trusted). Expired sessions are dropped on load, and a timer logs you out when the token expires. Mock login and demo account removed.
- [x] 2026-12-20: **Switched from localStorage to an httpOnly cookie.** `POST /user/token` sets `access_token` (`HttpOnly`, `SameSite=Lax`, `Secure` from `COOKIE_SECURE`, `Max-Age` = token lifetime) and returns only `{ username, id, role, expires_at }`. New `POST /user/logout` deletes the cookie. CORS has `allow_credentials=True`; every frontend `fetch` uses `credentials: "include"`.
- [x] 2026-12-20: `user_api/dependencies.py`: shared `get_db`, JWT settings, `create_access_token`, and `get_current_user` (reads + verifies the cookie; 401 for missing, tampered, or expired). `GET /user/me` returns your own row (id from the token) via `MeResponse`, so `hashed_password` never leaves the server.
- [x] 2026-12-20: Frontend asks `/user/me` on page load (`user` is `undefined` while checking → "Loading…", so a refresh doesn't flash to /login). Logout calls the server. Old `nextrole.auth` token in localStorage is deleted.
- [x] 2026-12-20: Started a Python `user_api` (FastAPI + SQLAlchemy + Alembic + PostgreSQL) with a `users` table migration. Routers `auth.py` and `user.py` exist but have no endpoints yet.
- [x] 2026-12-26: Navbar shows the logged-in user's own name instead of the hard-coded one.

## To do
- [ ] Validate every signup field again on the server (Pydantic), never trust the browser's checks.
- [ ] Protect `/api/profile` and `/api/saved` with `user_dependency`.
- [ ] Set `COOKIE_SECURE=true` in production (HTTPS).
- [ ] Admin-only endpoints (e.g. `GET /admin/users`), 403 for members.
- [ ] Log out when any API call returns 401.
- [ ] Decide where auth lives: README says the browser talks only to Node (`jobs_api`), but auth is being built in Python (`user_api`).

## What I learned
- **Mock first, swap later:** all login network code is in one function (`loginRequest`). The page and context don't care whether it's fake or real.
- **Layout route:** a `<Route element={<RequireAuth />}>` with no `path` wraps child routes. It renders `<Outlet />` (the matched child), so one guard protects every page.
- **`<Navigate replace>`:** replaces the history entry, so pressing Back after the redirect doesn't bounce you to the protected page again.
- **E.164 phone format:** store and send phone numbers as `+<country code><number>` with no spaces, so the same number always looks the same in the database.
- **Dial codes aren't unique:** the US and Canada are both `+1`, so the dropdown uses the ISO country code (`US`, `CA`) as the `<option>` value.
- **Flag emojis don't show on Windows:** they show as two letters (e.g. "IN"), so the dropdown shows the country code as text instead.
- **One state object for a big form:** `form` + `updateField(name, value)` instead of seven `useState`s; `setForm(prev => ({ ...prev, [name]: value }))` copies the old object and changes one key.
- **Controlled component:** `PhoneInput` doesn't keep its own state; the parent passes `value` and `onChange`, so login and signup can both reuse it.
- **Lift shared UI out:** `AuthCard` and `formStyles.js` stop login and signup drifting apart visually.
- **CORS:** the browser blocks React (port 5173) from calling FastAPI (port 8000) unless the API allows that origin. List trusted origins only.
- **Never let the client choose permissions:** anyone can call the API without your frontend (curl, Postman, DevTools), so fields like `role` must be set by the server.
- **JWT:** `header.payload.signature`. Anyone can READ the payload (it's only base64), but only the server can SIGN it, so changing `role` breaks the signature. Never put secrets in the payload.
- **httpOnly cookie vs localStorage:** JavaScript can read localStorage, so an XSS script could steal a token there. An httpOnly cookie is invisible to JavaScript; the browser sends it automatically.
- **SameSite=Lax:** the browser won't attach the cookie to POSTs started by other sites, which blocks CSRF.
- **localhost vs 127.0.0.1:** different sites for cookies. Open the app at `http://localhost:5173`, matching `CORS_ORIGINS`.
- **`.env` needs a final newline:** appending to a file without one glues the new line onto the last one.
- **Frontend guards are only for UX:** anyone can edit localStorage. Real security comes from the backend checking the token on every request.

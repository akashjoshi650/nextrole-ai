// Talks to the Python user API (user_api/) about logging in and signing up.
//
// Login uses an httpOnly COOKIE that the server sets. JavaScript never sees
// the token: the browser stores it and sends it with every request by itself.
// That's why every fetch here has `credentials: "include"`: React (port 5173)
// and the API (port 8000) are different origins, and without it the browser
// would neither save the cookie nor send it.

import { USER_API_URL, readApiError } from "./config";

// Shared fetch wrapper: JSON in, cookies on, readable errors out.
async function request(path, { method = "GET", body } = {}) {
  let response;
  try {
    response = await fetch(`${USER_API_URL}${path}`, {
      method,
      credentials: "include", // send/receive the login cookie
      headers: body ? { "Content-Type": "application/json" } : undefined,
      body: body ? JSON.stringify(body) : undefined,
    });
  } catch {
    // fetch only throws when there's no response at all: server not running,
    // wrong URL, or blocked by CORS.
    throw new Error("Can't reach the server. Is user_api running on port 8000?");
  }
  return response;
}

async function requestOk(path, options) {
  const response = await request(path, options);
  if (!response.ok) {
    throw new Error(await readApiError(response));
  }
  return response;
}

// Server's { username, id, role, expires_at } -> the shape the app uses.
function toSessionUser(data) {
  return {
    username: data.username,
    id: data.id,
    role: data.role,
    expiresAt: new Date(data.expires_at).getTime(), // ms, for setTimeout
  };
}

// POST /user/token. The server checks the password and sets the cookie.
// `identifier` is a username or full phone number ("+919876543210");
// `method` tells the server which column to look in: "username" | "phone".
export async function loginRequest(identifier, password, method) {
  const response = await requestOk("/user/token", {
    method: "POST",
    body: { username: identifier.trim(), password, method },
  });
  return toSessionUser(await response.json());
}

// GET /user/me. "Who am I?" Used on page load: the cookie is invisible to
// JavaScript, so asking the server is the only way to know if we're logged in.
// Returns the user, or null if not logged in / session expired (401).
export async function fetchCurrentUser() {
  const response = await request("/user/me");
  if (response.status === 401) return null;
  if (!response.ok) throw new Error(await readApiError(response));
  return toSessionUser(await response.json());
}

// POST /user/logout. JavaScript can't delete an httpOnly cookie, so the
// server does it.
export async function logoutRequest() {
  await request("/user/logout", { method: "POST" });
}

// PUT /user/create_user.
// `details` = { firstName, lastName, username, email, phone, password }.
// The signup page has already checked the format of each field, but the server
// validates again (never trust the browser). Throws on failure.
export async function signupRequest(details) {
  // JavaScript uses camelCase, the Python API uses snake_case.
  // Note: no `role` here; the server always makes new users "member".
  await requestOk("/user/create_user", {
    method: "PUT",
    body: {
      username: details.username,
      email: details.email,
      first_name: details.firstName,
      last_name: details.lastName,
      phone_number: details.phone,
      password: details.password,
    },
  });
  // 201 Created. The endpoint returns no cookie, so the user logs in next.
}

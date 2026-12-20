// Talks to the Python user API (user_api/) about logging in and signing up.
// Passwords are sent to the server over the request body; the server stores
// only a bcrypt HASH and checks against it. Nothing secret lives in this file.

import { USER_API_URL, readApiError } from "./config";

// Shared fetch wrapper: sends JSON, turns "server not running" and FastAPI
// error responses into an Error with a readable message.
async function postJson(path, method, body) {
  let response;
  try {
    response = await fetch(`${USER_API_URL}${path}`, {
      method,
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
  } catch {
    // fetch only throws when there's no response at all: server not running,
    // wrong URL, or blocked by CORS.
    throw new Error("Can't reach the server. Is user_api running on port 8000?");
  }
  if (!response.ok) {
    throw new Error(await readApiError(response));
  }
  return response;
}

// A JWT is three base64url parts: header.payload.signature.
// This reads the middle part so the UI can show the username/role and know
// when the token expires. It does NOT verify the signature (only the server
// can, because only it has SECRET_KEY), so never trust this for security:
// the server re-checks the token on every request.
export function decodeJwtPayload(token) {
  try {
    const base64 = token.split(".")[1].replace(/-/g, "+").replace(/_/g, "/");
    return JSON.parse(atob(base64));
  } catch {
    return null; // not a valid JWT
  }
}

// REAL: POST /user/token.
// `identifier` is what the user typed: a username, or a full phone number
// ("+919876543210"). `method` tells the server which column to look in:
// "username" | "phone".
// Returns { username, id, role, token, expiresAt } or throws.
export async function loginRequest(identifier, password, method) {
  const response = await postJson("/user/token", "POST", {
    username: identifier.trim(),
    password,
    method,
  });
  const { access_token: token } = await response.json();

  const payload = decodeJwtPayload(token);
  if (!payload) {
    throw new Error("The server sent an invalid login token.");
  }
  return {
    username: payload.sub,
    id: payload.id,
    role: payload.role,
    token,
    expiresAt: payload.exp * 1000, // JWT `exp` is in seconds, JavaScript uses ms
  };
}

// REAL: PUT /user/create_user.
// `details` = { firstName, lastName, username, email, phone, password }.
// The signup page has already checked the format of each field, but the server
// validates again (never trust the browser). Throws on failure.
export async function signupRequest(details) {
  // JavaScript uses camelCase, the Python API uses snake_case.
  // Note: no `role` here; the server always makes new users "member".
  await postJson("/user/create_user", "PUT", {
    username: details.username,
    email: details.email,
    first_name: details.firstName,
    last_name: details.lastName,
    phone_number: details.phone,
    password: details.password,
  });
  // 201 Created. The endpoint returns no token, so the user logs in next.
}

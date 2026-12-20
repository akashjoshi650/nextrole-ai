// Talks to the backend about logging in and signing up.
//
// signupRequest: REAL, calls user_api.
// loginRequest:  TEMPORARY MOCK until user_api has a login endpoint
//                (POST /auth/token). Then replace its body with a fetch() and
//                keep the return shape { username, token }.
//
// WARNING: the mock below is not how real login works. Everything here runs
// in the browser, so anyone can read it in DevTools. Real passwords are sent
// to the server, which stores only a bcrypt HASH.

import { loadFromStorage } from "../context/storage";
import { USER_API_URL, readApiError } from "./config";

// Accounts made by the OLD mock signup (before it called the real API).
// Kept readable so those still log in until the real login endpoint exists.
const MOCK_USERS_KEY = "nextrole.mockUsers";

const DEMO_USER = {
  username: "akki",
  email: "akki@example.com",
  phone: "+919876543210", // stored in international (E.164) format: +<country><number>
  password: "password123",
};

function getAllUsers() {
  return [DEMO_USER, ...loadFromStorage(MOCK_USERS_KEY, [])];
}

// Pretend the network takes a moment, so the loading state is visible.
function fakeNetworkDelay() {
  return new Promise((resolve) => setTimeout(resolve, 500));
}

// `identifier` is either a username ("akki") or a full phone number
// ("+919876543210"). The login page builds it; the server decides which it is.
export async function loginRequest(identifier, password) {
  await fakeNetworkDelay();

  const id = identifier.trim().toLowerCase();
  if (!id || !password) {
    throw new Error("Please fill in all fields.");
  }

  const user = getAllUsers().find((u) => u.username === id || u.phone === id);

  // Same message for every failure, so nobody can learn which accounts exist.
  if (!user || user.password !== password) {
    throw new Error("Invalid credentials. Check your details and try again.");
  }

  return { username: user.username, token: "mock-token" };
}

// REAL: creates the account in Postgres via user_api (PUT /user/create_user).
// `details` = { firstName, lastName, username, email, phone, password }.
// The signup page has already checked the format of each field, but the server
// validates again (never trust the browser). Throws an Error with a readable
// message if the server says no, so the page can show it.
export async function signupRequest(details) {
  let response;
  try {
    response = await fetch(`${USER_API_URL}/user/create_user`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      // JavaScript uses camelCase, the Python API uses snake_case.
      // Note: no `role` here; the server always makes new users "member".
      body: JSON.stringify({
        username: details.username,
        email: details.email,
        first_name: details.firstName,
        last_name: details.lastName,
        phone_number: details.phone,
        password: details.password,
      }),
    });
  } catch {
    // fetch only throws when there's no response at all: server not running,
    // wrong URL, or blocked by CORS.
    throw new Error("Can't reach the server. Is user_api running on port 8000?");
  }

  if (!response.ok) {
    throw new Error(await readApiError(response));
  }
  // 201 Created. The endpoint returns no body and no token, so the user logs in next.
}

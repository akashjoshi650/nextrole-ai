import { USER_API_URL, readApiError } from "./config";

// Shared by files.js and profile.js: sends the login cookie, turns errors into
// readable messages, and returns the JSON answer.
export async function send(path, options) {
  let response;
  try {
    response = await fetch(`${USER_API_URL}${path}`, {
      credentials: "include", // send the login cookie
      ...options,
    });
  } catch {
    throw new Error("Can't reach the server. Is user_api running on port 8000?");
  }
  if (!response.ok) throw new Error(await readApiError(response));
  return response.json();
}

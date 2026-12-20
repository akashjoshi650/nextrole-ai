// Where the Python user API (user_api/) runs.
// Override it with VITE_USER_API_URL in frontend/.env.local (see .env.example).
// Vite only exposes env vars that start with VITE_, and they end up in the
// JavaScript the browser downloads, so NEVER put secrets in them.
export const USER_API_URL = import.meta.env.VITE_USER_API_URL ?? "http://localhost:8000";

// FastAPI sends errors as { "detail": ... }:
//   400 from our own HTTPException -> detail is a string ("Username already exists")
//   422 from Pydantic validation   -> detail is a list of { loc, msg }
// This turns either shape into one readable message.
export async function readApiError(response) {
  try {
    const body = await response.json();
    if (typeof body.detail === "string") return body.detail;
    if (Array.isArray(body.detail)) {
      return body.detail
        .map((d) => `${d.loc?.at(-1) ?? "field"}: ${d.msg}`)
        .join(". ");
    }
  } catch {
    // body wasn't JSON (e.g. the server crashed with an HTML error page)
  }
  return `Something went wrong (error ${response.status}). Please try again.`;
}

import { send } from "./client";

// Both return { name, about }.
export function fetchProfile() {
  return send("/user/me/profile");
}

export function updateProfile({ name, about }) {
  return send("/user/me/profile", {
    method: "PUT",
    headers: { "Content-Type": "application/json" }, // text, so JSON (files use FormData)
    body: JSON.stringify({ name, about }),
  });
}

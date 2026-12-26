import { send } from "./client";
import { USER_API_URL } from "./config";

export function fetchFiles() {
  return send("/user/me/files");
}

export function uploadPhoto(blob) {
  const form = new FormData();
  form.append("file", blob, "photo.jpg"); // "file" must match the Python parameter name
  return send("/user/me/photo", { method: "PUT", body: form });
}

export function deletePhoto() {
  return send("/user/me/photo", { method: "DELETE" });
}

export function getPhotoUrl(version) {
  return version ? `${USER_API_URL}/user/me/photo?v=${version}` : null;
}

export const RESUME_URL = `${USER_API_URL}/user/me/resume`;

export function uploadResume(file) {
  const form = new FormData();
  form.append("file", file);
  return send("/user/me/resume", { method: "PUT", body: form });
}

export function deleteResume() {
  return send("/user/me/resume", { method: "DELETE" });
}

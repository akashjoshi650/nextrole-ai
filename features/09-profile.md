# Profile

**Status:** 🟡 Name, about and photo saved on the server; extras to do
**Started:** 2026-10-27 · **Last updated:** 2026-12-26
**Files:** `frontend/src/pages/ProfilePage.jsx`, `frontend/src/context/ProfileContext.js`, `frontend/src/context/ProfileProvider.jsx`, `frontend/src/api/files.js`, `frontend/src/components/Navbar/Profile.jsx`, `frontend/src/api/profile.js`, `frontend/src/api/client.js`, `user_api/routers/profile.py`, `user_api/schemas/profile.py`, `user_api/routers/files.py`, `user_api/utils/storage.py`, `user_api/models.py`

## Why
The profile is the input to the AI: the "describe yourself" text is used to find jobs and calculate the match score.

## Done
- [x] 2026-10-27: Shared profile state with Context (`useProfile()` → `profile`, `saveProfile`). Profile shape: `{ name, photo, about }`.
- [x] 2026-10-27: Change display name.
- [x] 2026-10-27: Upload a profile photo: checks type and size (≤ 5 MB), crops it to a square, and resizes it to 256×256 with a `<canvas>`. Remove photo falls back to initials.
- [x] 2026-10-27: "Describe yourself" textarea (max 2000 chars, live counter, hint text on what to write).
- [x] 2026-10-27: Draft → Save flow. Edits stay in a draft until **Save changes**. **Cancel** resets. Both buttons are disabled until something changes. Shows success/error messages.
- [x] 2026-10-27: Navbar avatar and name update after saving.
- [x] 2026-10-27: Persists in `localStorage` (key `nextrole.profile`).
- [x] 2026-12-26: Private S3 bucket for uploads. `user_api/utils/storage.py` (`save_file`, `read_file`, `delete_file`) is the only file that talks to S3. Settings: `S3_BUCKET`, `AWS_REGION`, `AWS_PROFILE` in `user_api/.env`.
- [x] 2026-12-26: New `users` columns `photo_key` and `resume_*` (migration `c4b8b2c6006e`). The database stores only the file's key, not the file.
- [x] 2026-12-26: Photo API: `PUT /user/me/photo` (max 5 MB, JPG/PNG/WebP, re-saved as a 256×256 JPEG, old photo deleted) and `GET /user/me/photo`. Login required, and you only ever get your own photo. S3 problems return 503.
- [x] 2026-12-26: `GET /user/me/files` (does this user have a photo?) and `DELETE /user/me/photo`.
- [x] 2026-12-26: Profile page and navbar use the photo API. Photos upload as soon as you pick them (no "Save changes" needed), survive a refresh, and are tied to the logged-in user. `useProfile()` now also gives `photoUrl` and `changePhoto(blob or null)`.
- [x] 2026-12-26: **Name and "Describe yourself" moved from localStorage to Postgres.** New `users` columns `display_name` and `about` (migration `5d5829ff9f2b`). `GET`/`PUT /user/me/profile` checks the limits (name 1–60, about max 2000). Until you save, the name is your signup name.
- [x] 2026-12-26: The form waits until the profile has loaded, keeps your text if saving fails, and the navbar shows the logged-in user's own name.

## To do
- [ ] Add a `profile_version` that increases on every save, so cached AI matches know when to recalculate (see [AI matching](13-ai-matching.md)).
- [ ] Optional structured fields: skills list, years of experience, preferred location / job type.
- [ ] Warn before leaving the page with unsaved changes.

## What I learned
- **Draft state:** without it, the navbar would change on every keystroke and there would be no way to cancel.
- **Resizing images:** phone photos are several MB. A 256px JPEG is about 20 KB and fits easily in localStorage (about 5 MB total).
- **Hidden file input + ref:** the native file picker is hard to style, so a styled button calls `inputRef.current.click()`.
- **Private bucket:** the browser never opens S3. FastAPI checks the login cookie, fetches the file and returns it.
- **Never trust the browser:** a text file renamed `fake.jpg` passes a filename check, so the server opens the image with Pillow to prove it is real.
- **Safe replace order:** save the new file, update the database, then delete the old file. A failure never loses the photo.
- **`FormData`:** sends files. Never set `Content-Type` yourself; the browser adds the boundary the server needs.
- **`?v=` in the photo URL:** changes with every upload, so the browser never shows the old photo from its cache.
- **Wait before showing a form:** if it appears empty before the data loads, pressing Save could overwrite the real details with blanks.
- **Check limits on the server too:** `maxLength` in the browser is easy to skip, so Pydantic checks again and returns 422.

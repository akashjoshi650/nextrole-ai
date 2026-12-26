# Resume upload

**Status:** 🟡 Upload works (S3); reading the text for AI to do
**Started:** 2026-10-27 · **Last updated:** 2026-12-26
**Files:** `frontend/src/components/Main/pages/ProfilePage.jsx` (right-hand "Resume" card), `frontend/src/api/files.js`, `frontend/src/context/ProfileProvider.jsx`, `user_api/routers/files.py`, `user_api/utils/storage.py`

## Why
The resume gives the AI much better information than a short description, which makes match scores more accurate.

## Done
- [x] 2026-10-27: Resume card on the right of the Profile page (stacks below the form on smaller screens).
- [x] 2026-10-27: Drag-and-drop zone or click to browse.
- [x] 2026-10-27: Accepts PDF / DOC / DOCX up to 5 MB, with error messages.
- [x] 2026-10-27: Shows the chosen file (type badge, name, size) with a Remove button.
- [x] 2026-10-27: Note telling the user the file isn't uploaded yet.
- [x] 2026-12-26: Resume API in `user_api`: `PUT`, `GET` and `DELETE /user/me/resume`. PDF only (must start with `%PDF-`), max 5 MB, stored in the private S3 bucket. Login required, and you only ever get your own.
- [x] 2026-12-26: Uploads as soon as you pick or drop a file, and is still there after a refresh. View, Replace and Remove; errors show inside the card. Word files are no longer accepted.

## To do
- [ ] Extract the text from the PDF (e.g. with `pypdf`) for AI matching.
- [ ] Save the extracted text in `profiles` and bump `profile_version`.

## What I learned
- **Drag and drop:** `onDragOver` must call `event.preventDefault()`, or the browser opens the file instead of dropping it.
- **`input.value = ""` after picking:** lets you pick the same file again (otherwise `onChange` doesn't fire).
- **File extensions prove nothing:** anyone can rename a file to `.pdf`, so the server checks the first bytes (`%PDF-`).
- **`Content-Disposition: inline`:** opens the PDF in the browser; `attachment` would download it.
- **`Cache-Control: no-store`:** the browser keeps no copy of a private file.

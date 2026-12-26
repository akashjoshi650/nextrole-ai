import { useEffect, useState } from "react";
import {
  deletePhoto,
  deleteResume,
  fetchFiles,
  getPhotoUrl,
  uploadPhoto,
  uploadResume,
} from "../api/files";
import { fetchProfile, updateProfile } from "../api/profile";
import { useAuth } from "./AuthContext";
import { ProfileContext } from "./ProfileContext";

// The logged-in user's name, description, photo and resume. All of it is on the server.
function ProfileProvider({ children }) {
  const { user } = useAuth();
  const userId = user?.id;

  // Each piece remembers WHOSE it is (userId), so the next person to log in
  // never sees the previous person's details.
  const [savedProfile, setSavedProfile] = useState({
    userId: null,
    data: null, // { name, about }
    error: null,
  });
  const [photo, setPhoto] = useState({ userId: null, version: null });
  const [savedResume, setSavedResume] = useState({ userId: null, info: null });

  // After login (or a refresh), load this user's details from the server.
  useEffect(() => {
    if (!userId) return;
    let cancelled = false;
    fetchProfile()
      .then((data) => {
        if (!cancelled) setSavedProfile({ userId, data, error: null });
      })
      .catch((error) => {
        if (!cancelled)
          setSavedProfile({ userId, data: null, error: error.message });
      });
    fetchFiles()
      .then((files) => {
        if (cancelled) return;
        setPhoto({ userId, version: files.photo_version });
        setSavedResume({ userId, info: files.resume });
      })
      .catch(() => {}); // couldn't load it: we just show initials
    return () => {
      cancelled = true;
    };
  }, [userId]);

  // `profile` is null until it has loaded.
  const isOwnProfile = savedProfile.userId === userId;
  const profile = isOwnProfile ? savedProfile.data : null;
  const profileError = isOwnProfile ? savedProfile.error : null;
  const photoUrl = photo.userId === userId ? getPhotoUrl(photo.version) : null;
  const resume = savedResume.userId === userId ? savedResume.info : null;

  // Pass a Blob to upload a photo, or null to remove it.
  async function changePhoto(blob) {
    const files = blob ? await uploadPhoto(blob) : await deletePhoto();
    setPhoto({ userId, version: files.photo_version });
  }

  // Pass a File to upload a resume, or null to remove it.
  async function changeResume(file) {
    const files = file ? await uploadResume(file) : await deleteResume();
    setSavedResume({ userId, info: files.resume });
  }

  // Throws if the server refuses, so the page can show why.
  async function saveProfile(nextProfile) {
    const data = await updateProfile(nextProfile);
    setSavedProfile({ userId, data, error: null });
  }

  return (
    <ProfileContext.Provider
      value={{
        profile,
        profileError,
        saveProfile,
        photoUrl,
        changePhoto,
        resume,
        changeResume,
      }}
    >
      {children}
    </ProfileContext.Provider>
  );
}

export default ProfileProvider;

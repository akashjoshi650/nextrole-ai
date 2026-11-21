// Fetches jobs from Remotive and returns them. Throws on failure.
export const getRemotiveJobs = async () => {
  const url =
    "https://remotive.com/api/remote-jobs?category=software-dev&limit=5";
  const response = await fetch(url);

  if (!response.ok) {
    throw new Error(
      `Remotive API responded with ${response.status} ${response.statusText}`,
    );
  }

  const data = await response.json();
  return data.jobs;
};

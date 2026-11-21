// Fetches jobs from Himalayas and returns them. Throws on failure.
export const getHimalayasJobs = async () => {
  const url = "https://himalayas.app/jobs/api/search?q=react&country=IN&page=1";
  const response = await fetch(url);

  if (!response.ok) {
    throw new Error(
      `Himalayas API responded with ${response.status} ${response.statusText}`,
    );
  }

  const data = await response.json();
  return data.jobs;
};

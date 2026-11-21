import { getHimalayasJobs } from "../providers/himalayas_provider.js";
import { getRemotiveJobs } from "../providers/remotive_provider.js";

// GET /api/jobs — merges all providers; one failing doesn't break the rest
export const getAllJobs = async (req, res) => {
  const results = await Promise.allSettled([
    getHimalayasJobs(),
    getRemotiveJobs(),
  ]);

  results
    .filter((result) => result.status === "rejected")
    .forEach((result) => console.error(result.reason.message));

  const jobs = results
    .filter((result) => result.status === "fulfilled")
    .flatMap((result) => result.value);

  res.status(200).json({
    data: jobs,
    message: "Success",
    statusText: "OK",
    success: true,
  });
};

// Wraps a provider into an Express handler for the single-source routes
const providerHandler = (provider) => async (req, res) => {
  try {
    const jobs = await provider();
    res.status(200).json({ data: jobs, success: true });
  } catch (error) {
    res.status(502).json({ success: false, error: error.message });
  }
};

export const remotiveJobsHandler = providerHandler(getRemotiveJobs);
export const himalayasJobsHandler = providerHandler(getHimalayasJobs);

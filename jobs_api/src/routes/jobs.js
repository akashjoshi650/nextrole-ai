import { Router } from "express";
import {
  getAllJobs,
  remotiveJobsHandler,
  himalayasJobsHandler,
} from "../controller/jobsController.js";

const router = Router();

// GET /api/jobs
router.route("/getRemotiveJobs").get(remotiveJobsHandler);
router.route("/getHimalayasJobs").get(himalayasJobsHandler);

router.route("/").get(getAllJobs);

export default router;

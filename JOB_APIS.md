# Free Job APIs — Node + Express Guide

A detailed, beginner-friendly guide to every **free** job-listing API worth using for NextRole.ai, and **exactly how to call each one from our Node + Express backend (`jobs_api/`)**.

For each API you'll find:

1. **What it is** and who it's good for
2. **How to get access** (key or no key)
3. **Endpoint + parameters**
4. **Rate limits and terms** (the rules you must follow)
5. **What the JSON response looks like** (an example, trimmed)
6. **A Node.js fetcher** you can drop into `jobs_api/src/services/sources/`
7. **How to normalize** its fields into our job shape

> **Checked:** November 2026. Free APIs change their limits and terms often. Before you build on one, open its docs link and re-check. Response examples below are **trimmed and illustrative** (real responses have more fields and real values) — always run the `curl` yourself first and look at the real JSON.

---

## Table of contents

- [0. Concepts you need first](#0-concepts-you-need-first)
- [1. Quick comparison](#1-quick-comparison)
- [2. Project setup in `jobs_api/`](#2-project-setup-in-jobs_api)
- [3. No-key APIs](#3-no-key-apis)
  - [3.1 Remotive](#31-remotive)
  - [3.2 RemoteOK](#32-remoteok)
  - [3.3 Himalayas](#33-himalayas)
  - [3.4 Jobicy](#34-jobicy)
  - [3.5 Arbeitnow](#35-arbeitnow)
  - [3.6 The Muse](#36-the-muse-key-optional)
  - [3.7 Greenhouse Job Board API](#37-greenhouse-job-board-api)
  - [3.8 Lever Postings API](#38-lever-postings-api)
- [4. Free-key APIs](#4-free-key-apis)
  - [4.1 Adzuna](#41-adzuna-best-for-india)
  - [4.2 Jooble](#42-jooble)
  - [4.3 JSearch (RapidAPI / OpenWeb Ninja)](#43-jsearch-rapidapi--openweb-ninja)
- [5. Others you might hear about](#5-others-you-might-hear-about)
- [6. Normalizing everything into one job shape](#6-normalizing-everything-into-one-job-shape)
- [7. Wiring it into Express](#7-wiring-it-into-express)
- [8. Fetching on a schedule with `node-cron`](#8-fetching-on-a-schedule-with-node-cron)
- [9. Error handling, retries and rate limits](#9-error-handling-retries-and-rate-limits)
- [10. Cleaning HTML descriptions](#10-cleaning-html-descriptions)
- [11. Which APIs should we use?](#11-which-apis-should-we-use)
- [12. Checklist before going live](#12-checklist-before-going-live)

---

## 0. Concepts you need first

| Term | What it means |
| --- | --- |
| **API** | A URL that returns data (usually JSON) instead of a web page. |
| **Endpoint** | One specific API URL, e.g. `https://remotive.com/api/remote-jobs`. |
| **HTTP method** | `GET` = "give me data" (almost all of these). `POST` = "here is a body of data, process it" (Jooble uses POST). |
| **Query params** | The `?key=value&key2=value2` part of a URL. Used for filters and paging. |
| **Path params** | Values inside the URL path, e.g. `/jobs/{country}/search/{page}` → `/jobs/in/search/1`. |
| **Headers** | Extra info sent with a request, e.g. `Accept: application/json` or an API key header. |
| **API key** | A secret string that identifies you. **Lives in `.env`, never in React code or git.** |
| **Rate limit** | How many requests you're allowed per minute/day/month. Go over it → `429 Too Many Requests` or a ban. |
| **Pagination** | Results come in pages. You ask for the next one with `page`, `offset`/`skip`, or a `cursor`. |
| **Cursor** | An opaque token the API gives you ("next page starts here"). You send it back unchanged to get the next page. |
| **Normalize** | Convert each API's different field names into **one shape** our app uses. |
| **Attribution** | Showing "via Remotive" + linking to the original listing. Most free APIs **require** this. |
| **`fetch`** | Built into Node 18+ (you have Node 22), so **no `axios` needed**. |

### The golden rule for this project

> **Never call a job API when a user opens the page.**
> Fetch on a **schedule** (every few hours) from Node → save to SQL Server → the React app reads from **our** `/api/jobs`.

Why? If 50 users open the site, that's 50 calls to Remotive — you'd blow the limit in minutes and get blocked. The app would also be slow and would break whenever the external API is down.

```
            every 6h (node-cron)
External APIs ─────────────────► Node fetchers ──► normalize ──► SQL Server
                                                                    │
React  ──── GET /api/jobs ────► Express ◄────── SELECT ─────────────┘
```

---

## 1. Quick comparison

| API | Key? | Coverage | Free limit (approx.) | Search filters | Description | Good for us? |
| --- | --- | --- | --- | --- | --- | --- |
| **Remotive** | No | Remote, worldwide, tech-heavy | ≤ 4 calls/day advised, > 2 req/min blocked | Weak (feed is small) | Full HTML | Starter only |
| **RemoteOK** | No | Remote, newest ~100 jobs | Be polite (1 req/s max) | `tags` | Full HTML | ✅ Yes |
| **Himalayas** | No (free key raises limit) | Remote, worldwide | Keyed: 60/min, 10k/day | Good (country, seniority, type…) | Full HTML + salary | ✅ Yes |
| **Jobicy** | No | Remote, last 7 days | Sync ≤ once/hour | `geo`, `industry`, `tag` | Full HTML + salary | ✅ Yes |
| **Arbeitnow** | No | Europe (Germany), UK version too | Not published | `page`, `visa_sponsorship` | Full HTML | Optional |
| **The Muse** | Optional | US-heavy, all jobs | 500/h no key, 3,600/h with key | `category`, `level`, `location`, `company` | Full HTML | Optional |
| **Greenhouse** | No | One company per call | Not published, be polite | Per company | Full HTML | ✅ Yes (best quality) |
| **Lever** | No | One company per call | Not published, be polite | `location`, `team`, `commitment`… | Full + plain text | ✅ Yes (best quality) |
| **Adzuna** | Free key | 16+ countries **incl. India** | 25/min, 250/day, 2,500/month | `what`, `where`, salary, sort | **Snippet only** | ✅ Yes (India) |
| **Jooble** | Free key (by form) | 60+ countries incl. India | Set per key | `keywords`, `location` | **Snippet only** | Optional |
| **JSearch** | Free key | Google for Jobs (LinkedIn, Indeed, Naukri…) | **200 requests/month** | Rich (`query`, `country`, `date_posted`…) | Full text | ✅ Small doses |

**Snippet only** means you get ~200 characters of the description, not the full text. That matters for our AI matching (Phase 4), which needs the full description to extract skills.

---

## 2. Project setup in `jobs_api/`

### 2.1 Folder structure we'll add

```
jobs_api/
├── .env                       ← secrets (never commit)
├── .env.example               ← same keys, empty values (commit this)
└── src/
    ├── app.js
    ├── server.js
    ├── routes/jobs.js
    ├── controller/jobsController.js
    ├── services/
    │   ├── http.js            ← shared fetch helper (timeout, retry, errors)
    │   ├── normalize.js       ← stripHtml, toISODate, makeJob
    │   ├── importJobs.js      ← runs all sources, dedupes, saves
    │   └── sources/
    │       ├── remotive.js
    │       ├── remoteok.js
    │       ├── himalayas.js
    │       ├── jobicy.js
    │       ├── arbeitnow.js
    │       ├── themuse.js
    │       ├── greenhouse.js
    │       ├── lever.js
    │       ├── adzuna.js
    │       ├── jooble.js
    │       └── jsearch.js
    └── jobs/
        └── scheduler.js       ← node-cron schedule
```

**Why this split?**
- `routes/` only says *which URL* goes to *which function*.
- `controller/` handles the request/response (reads `req`, sends `res`).
- `services/` is the real work (calling APIs, cleaning data). It doesn't know about Express at all, so you can run it from a cron job, a script or a test.
- One file per source means one broken API never breaks the others, and adding a new source is just one new file.

### 2.2 `.env` and `.env.example`

Our `package.json` already loads `.env` with `node --env-file-if-exists=.env`, so `process.env.X` just works (no `dotenv` package).

```bash
# jobs_api/.env.example
PORT=4000
CORS_ORIGIN=http://localhost:5173

# Adzuna — https://developer.adzuna.com/signup
ADZUNA_APP_ID=
ADZUNA_APP_KEY=

# Jooble — request a key at https://jooble.org/api/about
JOOBLE_API_KEY=

# JSearch via RapidAPI — https://rapidapi.com (search "JSearch", subscribe to Basic/free)
RAPIDAPI_KEY=

# Himalayas (optional — raises rate limits)
HIMALAYAS_API_KEY=

# The Muse (optional — raises rate limit from 500/h to 3600/h)
THEMUSE_API_KEY=

# Who we are (some APIs like a contact in the User-Agent)
APP_USER_AGENT=NextRole.ai/0.1 (contact: you@example.com)
```

> ⚠️ Add `.env` to a root `.gitignore` (CLAUDE.md notes there isn't one yet). If a key ever gets committed, **regenerate it** on the provider's site — deleting the commit isn't enough.

### 2.3 Shared HTTP helper — `src/services/http.js`

Every fetcher needs the same things: a timeout, JSON parsing, a clear error, and polite handling of `429`. Write it once:

```js
// src/services/http.js
const DEFAULT_TIMEOUT_MS = 15_000;

/**
 * Small wrapper around fetch:
 * - aborts after a timeout (so a slow API can't hang our cron job forever)
 * - throws a helpful error on non-2xx responses
 * - retries once on 429 / 5xx, respecting the Retry-After header
 */
export async function fetchJson(url, options = {}, { retries = 1 } = {}) {
  const res = await fetch(url, {
    ...options,
    headers: {
      Accept: "application/json",
      "User-Agent": process.env.APP_USER_AGENT || "NextRole.ai/0.1",
      ...options.headers,
    },
    signal: AbortSignal.timeout(options.timeoutMs ?? DEFAULT_TIMEOUT_MS),
  });

  if ((res.status === 429 || res.status >= 500) && retries > 0) {
    const retryAfterSec = Number(res.headers.get("retry-after")) || 5;
    console.warn(`[http] ${res.status} from ${new URL(url).host}, retrying in ${retryAfterSec}s`);
    await new Promise((r) => setTimeout(r, retryAfterSec * 1000));
    return fetchJson(url, options, { retries: retries - 1 });
  }

  if (!res.ok) {
    const body = await res.text().catch(() => "");
    throw new Error(`HTTP ${res.status} from ${new URL(url).host}: ${body.slice(0, 200)}`);
  }

  return res.json();
}

/** Build a URL with query params, skipping empty values. */
export function buildUrl(base, params = {}) {
  const url = new URL(base);
  for (const [key, value] of Object.entries(params)) {
    if (value === undefined || value === null || value === "") continue;
    if (Array.isArray(value)) value.forEach((v) => url.searchParams.append(key, v));
    else url.searchParams.set(key, String(value));
  }
  return url.toString();
}
```

> **Why `URL` + `searchParams` instead of string concatenation?** It URL-encodes for you. `react developer` becomes `react+developer` automatically. With manual strings, a space or `&` in a search term would silently break the request.

> **Never log full URLs that contain keys** (Adzuna and Jooble put the key in the URL). That's why the error above only logs `url.host`.

### 2.4 Normalize helpers — `src/services/normalize.js`

```js
// src/services/normalize.js

/** Turn HTML into readable plain text (good enough for cards + the LLM). */
export function stripHtml(html = "") {
  return String(html)
    .replace(/<(br|\/p|\/li|\/h\d)>/gi, "\n")
    .replace(/<li>/gi, "• ")
    .replace(/<[^>]+>/g, "")
    .replace(/&nbsp;/g, " ")
    .replace(/&amp;/g, "&")
    .replace(/&lt;/g, "<")
    .replace(/&gt;/g, ">")
    .replace(/&quot;/g, '"')
    .replace(/&#39;/g, "'")
    .replace(/\n{3,}/g, "\n\n")
    .trim();
}

/** Accept ISO strings, Unix seconds, or Unix milliseconds → ISO string. */
export function toISODate(value) {
  if (value === undefined || value === null || value === "") return null;
  if (typeof value === "number") {
    const ms = value < 1e12 ? value * 1000 : value; // seconds vs milliseconds
    return new Date(ms).toISOString();
  }
  const d = new Date(value);
  return Number.isNaN(d.getTime()) ? null : d.toISOString();
}

/**
 * The ONE shape every source must return.
 * Matches frontend/src/data/jobs.js, plus DB fields (source, externalId, url…).
 */
export function makeJob(fields) {
  return {
    source: fields.source,                 // "remotive", "adzuna", ...
    externalId: String(fields.externalId), // the provider's id (for dedupe)
    title: fields.title?.trim() ?? "",
    company: fields.company?.trim() ?? "Unknown",
    companyLogo: fields.companyLogo ?? null,
    location: fields.location ?? "",
    remote: Boolean(fields.remote),
    type: fields.type ?? null,             // "Full-time", "Contract", ...
    level: fields.level ?? null,           // often null → AI fills it later
    salaryMin: fields.salaryMin ?? null,
    salaryMax: fields.salaryMax ?? null,
    salaryCurrency: fields.salaryCurrency ?? null,
    salaryPeriod: fields.salaryPeriod ?? null, // "year", "month", "hour"
    salaryText: fields.salaryText ?? null,     // when salary is only free text
    description: fields.description ?? "",     // plain text
    descriptionIsSnippet: Boolean(fields.descriptionIsSnippet),
    skills: fields.skills ?? [],
    url: fields.url,                       // where the user applies (keep attribution!)
    postedAt: toISODate(fields.postedAt),
  };
}
```

---

## 3. No-key APIs

These need **no signup**. Paste the `curl` URL into your browser to see real data immediately.

### 3.1 Remotive

**What:** A curated remote-jobs board. The API our Python prototype (`utils/jobs_api.py`) uses.

**⚠️ 2026 reality check:** the public feed has become **very small**. Third-party monitors reported only around 17 jobs in the whole feed in September 2026, down from ~42 in July, and reported that `category`/`search` filters were being ignored. Remotive now also sells a private, paid API. Fine for learning; don't rely on it as the main source.

- **Docs:** https://github.com/remotive-com/remote-jobs-api
- **Endpoint:** `GET https://remotive.com/api/remote-jobs`
- **Params (documented):**
  - `category` — slug from `GET https://remotive.com/api/remote-jobs/categories` (e.g. `software-dev`)
  - `search` — keyword
  - `company_name`
  - `limit` — max number of jobs
- **Auth:** none
- **Limits & terms:**
  - At most **~4 calls per day**; callers above **2 requests/minute get blocked**
  - Jobs are **delayed 24 hours**
  - You **must** link back to the Remotive job URL and name Remotive as the source

```bash
curl "https://remotive.com/api/remote-jobs?category=software-dev&limit=5"
```

**Response shape:**

```json
{
  "0-legal-notice": "Remotive API Legal Notice ... link back ...",
  "job-count": 17,
  "jobs": [
    {
      "id": 2081234,
      "url": "https://remotive.com/remote-jobs/software-dev/senior-node-js-engineer-2081234",
      "title": "Senior Node.js Engineer",
      "company_name": "Acme",
      "company_logo": "https://remotive.com/job/2081234/logo",
      "category": "Software Development",
      "tags": ["node.js", "typescript", "aws"],
      "job_type": "full_time",
      "publication_date": "2026-11-10T08:12:44",
      "candidate_required_location": "Worldwide",
      "salary": "$90k - $120k",
      "description": "<p>We are looking for...</p>"
    }
  ]
}
```

**What to expect:**
- `job_type` is a slug: `full_time`, `contract`, `part_time`, `freelance`, `internship`, `other`.
- `salary` is **free text** (`"$90k - $120k"`, `"Competitive"`, or `""`), so don't try to sort by it.
- `tags` are useful as a starting point for `skills`.

**Node fetcher:**

```js
// src/services/sources/remotive.js
import { buildUrl, fetchJson } from "../http.js";
import { makeJob, stripHtml } from "../normalize.js";

const JOB_TYPES = {
  full_time: "Full-time", part_time: "Part-time", contract: "Contract",
  freelance: "Freelance", internship: "Internship",
};

export async function fetchRemotive({ search, category = "software-dev", limit = 100 } = {}) {
  const url = buildUrl("https://remotive.com/api/remote-jobs", { search, category, limit });
  const data = await fetchJson(url);

  return (data.jobs ?? []).map((j) =>
    makeJob({
      source: "remotive",
      externalId: j.id,
      title: j.title,
      company: j.company_name,
      companyLogo: j.company_logo,
      location: j.candidate_required_location || "Remote",
      remote: true,
      type: JOB_TYPES[j.job_type] ?? j.job_type,
      salaryText: j.salary || null,
      description: stripHtml(j.description),
      skills: j.tags ?? [],
      url: j.url,
      postedAt: j.publication_date,
    })
  );
}
```

---

### 3.2 RemoteOK

**What:** Pieter Levels' remote job board, running since 2015. Returns its **newest ~100 jobs** as one JSON array, with full descriptions and salary ranges.

- **Endpoint:** `GET https://remoteok.com/api`
- **Params:** `tags` — comma-separated (e.g. `?tags=javascript,node`). Without tags you get ~100 rows; each tag gives up to ~100 more.
- **Auth:** none. Send a real `User-Agent` header — requests without one may be refused.
- **Limits & terms:**
  - The feed is **delayed 24 hours**
  - You must **link back to the job on RemoteOK (a normal "follow" link, not `nofollow`) and mention RemoteOK as the source**
  - Be polite: one request per second at most, a few runs per day

```bash
curl -A "NextRole.ai/0.1" "https://remoteok.com/api?tags=node"
```

**Response shape — the trap:** the **first element is NOT a job**. It's a legal notice. Jobs start at index 1.

```json
[
  { "last_updated": 1794398463, "legal": "API Terms of Service: Please link back ... mention Remote OK as a source ..." },
  {
    "slug": "remote-senior-backend-engineer-acme-1131632",
    "id": "1131632",
    "epoch": 1794301000,
    "date": "2026-11-10T09:30:00+00:00",
    "company": "Acme",
    "company_logo": "https://remoteok.com/assets/img/jobs/....png",
    "position": "Senior Backend Engineer",
    "tags": ["backend", "node", "postgres"],
    "description": "<p>About us...</p>",
    "location": "Worldwide",
    "salary_min": 80000,
    "salary_max": 120000,
    "apply_url": "https://remoteok.com/remote-jobs/1131632/apply",
    "url": "https://remoteok.com/remote-jobs/remote-senior-backend-engineer-acme-1131632"
  }
]
```

**What to expect:**
- `salary_min` / `salary_max` are numbers in **USD per year**; `0` means "not given".
- `position` is the title (not `title`).
- `location` is free text and may be empty.

**Node fetcher:**

```js
// src/services/sources/remoteok.js
import { buildUrl, fetchJson } from "../http.js";
import { makeJob, stripHtml } from "../normalize.js";

export async function fetchRemoteOK({ tags = [] } = {}) {
  const url = buildUrl("https://remoteok.com/api", { tags: tags.join(",") });
  const data = await fetchJson(url);

  return data
    .filter((item) => item.id && item.position) // drops the legal-notice element
    .map((j) =>
      makeJob({
        source: "remoteok",
        externalId: j.id,
        title: j.position,
        company: j.company,
        companyLogo: j.company_logo || null,
        location: j.location || "Remote",
        remote: true,
        salaryMin: j.salary_min || null,
        salaryMax: j.salary_max || null,
        salaryCurrency: j.salary_min ? "USD" : null,
        salaryPeriod: j.salary_min ? "year" : null,
        description: stripHtml(j.description),
        skills: j.tags ?? [],
        url: j.url, // link to RemoteOK itself (attribution requirement)
        postedAt: j.date ?? j.epoch,
      })
    );
}
```

> **Why `.filter` instead of `.slice(1)`?** If RemoteOK ever removes or moves the legal element, `.slice(1)` would silently throw away a real job. Filtering by "has an id and a position" is safe either way.

---

### 3.3 Himalayas

**What:** A remote-job board with **excellent structured data**: salary min/max + currency, seniority, timezone and country restrictions.

- **Docs:** https://himalayas.app/docs/remote-jobs-api
- **Endpoints:**
  - `GET https://himalayas.app/jobs/api` — browse everything, **cursor-paginated**
  - `GET https://himalayas.app/jobs/api/search` — filtered search
  - `GET https://himalayas.app/jobs/api/companies/{company}/jobs/{slug}` — is one job still open? (`200` open, `410` closed, `404` not found)
- **Browse params:** `cursor` (send back `nextCursor` from the previous response), `limit` (default and max **20**). `offset` still exists but is deprecated.
- **Search params:** `q`, `country`, `worldwide`, `exclude_worldwide`, `seniority`, `employment_type`, `company`, `timezone`, `sort`, `page` (1-based)
- **Auth:** none needed. A **free key raises your limits**. Keys must stay server-side (never in the browser, URLs, git or logs).
- **Limits:** keyed accounts get **60 requests/minute and 10,000 per UTC day**; unkeyed requests share one public allowance. Data refreshes every **24 hours**, so polling more than once a day gains nothing.
- **Terms (important):**
  - Show a visible "via Himalayas" credit with a link to himalayas.app
  - The **Apply** button must use `applicationLink` (not the employer's own site)
  - You may show the jobs on your own site/app, but **don't pass them on** to other job boards, aggregators, Google Jobs or LinkedIn (so: no `JobPosting` structured data for these jobs)

```bash
curl "https://himalayas.app/jobs/api/search?q=react&country=IN&page=1"
curl "https://himalayas.app/jobs/api?limit=20"
```

**Response shape:**

```json
{
  "updatedAt": 1794398000,
  "nextCursor": "eyJpZCI6...",
  "limit": 20,
  "totalCount": 18542,
  "jobs": [
    {
      "title": "Frontend Engineer (React)",
      "excerpt": "Join our product team to build...",
      "companyName": "Acme",
      "companySlug": "acme",
      "companyLogo": "https://cdn.himalayas.app/...",
      "employmentType": "Full Time",
      "minSalary": 2400000,
      "maxSalary": 3600000,
      "currency": "INR",
      "salaryPeriod": "year",
      "seniority": ["Mid-level"],
      "locationRestrictions": ["India"],
      "timezoneRestrictions": [5.5],
      "categories": ["Frontend-Developer"],
      "parentCategories": ["Software Development"],
      "description": "<p>...</p>",
      "pubDate": 1794300000,
      "expiryDate": 1799400000,
      "applicationLink": "https://himalayas.app/companies/acme/jobs/frontend-engineer-react/apply",
      "guid": "https://himalayas.app/companies/acme/jobs/frontend-engineer-react"
    }
  ]
}
```

**What to expect:**
- `nextCursor` is **missing on the last page** — that's how you know to stop.
- `pubDate` / `expiryDate` are Unix seconds.
- `seniority` maps nicely to our `level` field — one of the few APIs that gives it.
- `guid` is a stable unique URL → good `externalId`.

**Node fetcher (with cursor pagination):**

```js
// src/services/sources/himalayas.js
import { buildUrl, fetchJson } from "../http.js";
import { makeJob, stripHtml } from "../normalize.js";

const headers = () =>
  process.env.HIMALAYAS_API_KEY
    ? { Authorization: `Bearer ${process.env.HIMALAYAS_API_KEY}` }
    : {};

function toJob(j) {
  return makeJob({
    source: "himalayas",
    externalId: j.guid,
    title: j.title,
    company: j.companyName,
    companyLogo: j.companyLogo,
    location: j.locationRestrictions?.length ? j.locationRestrictions.join(", ") : "Worldwide",
    remote: true,
    type: j.employmentType,
    level: j.seniority?.[0] ?? null,
    salaryMin: j.minSalary,
    salaryMax: j.maxSalary,
    salaryCurrency: j.currency,
    salaryPeriod: j.salaryPeriod,
    description: stripHtml(j.description),
    skills: j.categories ?? [],
    url: j.applicationLink, // required by their terms
    postedAt: j.pubDate,
  });
}

/** Filtered search, e.g. { q: "react", country: "IN" } */
export async function searchHimalayas({ q, country, seniority, page = 1 } = {}) {
  const url = buildUrl("https://himalayas.app/jobs/api/search", { q, country, seniority, page });
  const data = await fetchJson(url, { headers: headers() });
  return (data.jobs ?? []).map(toJob);
}

/** Browse feed, following the cursor for up to `maxPages` pages. */
export async function fetchHimalayas({ maxPages = 5 } = {}) {
  const jobs = [];
  let cursor;
  for (let i = 0; i < maxPages; i++) {
    const url = buildUrl("https://himalayas.app/jobs/api", { limit: 20, cursor });
    const data = await fetchJson(url, { headers: headers() });
    jobs.push(...(data.jobs ?? []).map(toJob));
    if (!data.nextCursor) break; // last page
    cursor = data.nextCursor;
    await new Promise((r) => setTimeout(r, 1000)); // be polite: 1 req/sec
  }
  return jobs;
}
```

> The exact header name for the Himalayas key may differ — check the docs page when you create a key. Everything works without one.

---

### 3.4 Jobicy

**What:** Remote jobs with structured salary, level and region filters. Only returns jobs **published in the last 7 days**, so it's a "what's new" feed.

- **Docs:** https://jobicy.com/jobs-rss-feed
- **Endpoint:** `GET https://jobicy.com/api/jobs`
- **Params:**
  - `count` — 1–100 per page (default 100)
  - `cursor` — `nextCursor` from previous response (valid 24h; changing filters mid-way returns `400`)
  - `geo` — region slug (`usa`, `europe`, `apac`, …)
  - `industry` — category slug (`engineering`, `marketing`, `data-science`, …)
  - `tag` — keyword matched against the job **title**
  - Get valid slugs from `?get=locations` and `?get=industries`
- **Auth:** none. (A Bearer key turns on their **paid** Commercial API — we don't need it.)
- **Limits & terms:**
  - Sync **no more than once per hour** — a few times a day is normal
  - Credit Jobicy and keep a link to the listing; don't present them as your own postings
  - You may cache/store data, but **mark closed or expired jobs as unavailable**
  - Sanitize `jobDescription` before rendering (it's HTML)
  - Free batch status check: `/api/jobs/status` (up to 100 IDs)

```bash
curl "https://jobicy.com/api/jobs?count=20&industry=engineering&tag=react"
curl "https://jobicy.com/api/jobs?get=locations"
```

**Response shape:**

```json
{
  "apiVersion": "2",
  "success": true,
  "statusCode": 200,
  "jobCount": 20,
  "hasMore": true,
  "nextCursor": "c_8d1e...",
  "lastUpdate": "2026-11-12T02:00:00+00:00",
  "appliedFilters": { "industry": "engineering", "tag": "react" },
  "jobs": [
    {
      "id": 129876,
      "url": "https://jobicy.com/jobs/129876-senior-react-developer",
      "jobTitle": "Senior React Developer",
      "companyName": "Acme",
      "companyLogo": "https://jobicy.com/data/...png",
      "jobIndustry": ["Engineering"],
      "jobType": ["Full-Time"],
      "jobGeo": "APAC",
      "jobLevel": "Senior",
      "jobExcerpt": "We are hiring a...",
      "jobDescription": "<p>...</p>",
      "pubDate": "2026-11-11 10:20:00",
      "salaryMin": 60000,
      "salaryMax": 85000,
      "salaryCurrency": "USD",
      "salaryPeriod": "yearly"
    }
  ]
}
```

**What to expect:** `jobType` and `jobIndustry` can be **arrays**; salary fields are often missing.

**Node fetcher:**

```js
// src/services/sources/jobicy.js
import { buildUrl, fetchJson } from "../http.js";
import { makeJob, stripHtml } from "../normalize.js";

export async function fetchJobicy({ industry = "engineering", geo, tag, count = 100 } = {}) {
  const url = buildUrl("https://jobicy.com/api/jobs", { count, industry, geo, tag });
  const data = await fetchJson(url);

  return (data.jobs ?? []).map((j) =>
    makeJob({
      source: "jobicy",
      externalId: j.id,
      title: j.jobTitle,
      company: j.companyName,
      companyLogo: j.companyLogo,
      location: j.jobGeo || "Remote",
      remote: true,
      type: [].concat(j.jobType ?? [])[0] ?? null,
      level: j.jobLevel ?? null,
      salaryMin: j.salaryMin ?? null,
      salaryMax: j.salaryMax ?? null,
      salaryCurrency: j.salaryCurrency ?? null,
      salaryPeriod: j.salaryPeriod ?? null,
      description: stripHtml(j.jobDescription),
      url: j.url,
      postedAt: j.pubDate,
    })
  );
}
```

> `[].concat(x)` turns a value **or** an array into an array, so it works whether `jobType` is `"Full-Time"` or `["Full-Time"]`.

---

### 3.5 Arbeitnow

**What:** Jobs from European (mostly German) companies, many remote, with a visa-sponsorship filter. There's also a UK version at `https://www.arbeitnow.co.uk/api/job-board-api`.

- **Docs:** https://www.arbeitnow.com/blog/job-board-api
- **Endpoint:** `GET https://www.arbeitnow.com/api/job-board-api`
- **Params:** `page`, `visa_sponsorship=true`
- **Auth:** none · **Limits:** not published — fetch a few pages, a few times a day.

```bash
curl "https://www.arbeitnow.com/api/job-board-api?page=1"
```

**Response shape:**

```json
{
  "data": [
    {
      "slug": "finance-manager-munich-206085",
      "company_name": "much. GmbH",
      "title": "Finance Manager (m/f/d)",
      "description": "<p>...</p>",
      "remote": false,
      "url": "https://www.arbeitnow.com/jobs/companies/much-gmbh/finance-manager-munich-206085",
      "tags": ["Management", "Team Leader"],
      "job_types": ["Permanent employment"],
      "location": "Munich",
      "created_at": 1794398463
    }
  ],
  "links": { "next": "https://www.arbeitnow.com/api/job-board-api?page=2" },
  "meta": { "current_page": 1 }
}
```

**What to expect:** `slug` is the unique id; `created_at` is Unix **seconds**; lots of German-language listings. Follow `links.next` until it's `null`.

**Node fetcher:**

```js
// src/services/sources/arbeitnow.js
import { buildUrl, fetchJson } from "../http.js";
import { makeJob, stripHtml } from "../normalize.js";

export async function fetchArbeitnow({ pages = 2, visaSponsorship } = {}) {
  const jobs = [];
  for (let page = 1; page <= pages; page++) {
    const url = buildUrl("https://www.arbeitnow.com/api/job-board-api", {
      page,
      visa_sponsorship: visaSponsorship,
    });
    const data = await fetchJson(url);
    for (const j of data.data ?? []) {
      jobs.push(
        makeJob({
          source: "arbeitnow",
          externalId: j.slug,
          title: j.title,
          company: j.company_name,
          location: j.location,
          remote: j.remote,
          type: j.job_types?.[0] ?? null,
          description: stripHtml(j.description),
          skills: j.tags ?? [],
          url: j.url,
          postedAt: j.created_at, // seconds → toISODate handles it
        })
      );
    }
    if (!data.links?.next) break;
  }
  return jobs;
}
```

---

### 3.6 The Muse (key optional)

**What:** US-heavy jobs of every kind, with **built-in `category` and `level` filters**.

- **Docs:** https://www.themuse.com/developers/api/v2
- **Endpoint:** `GET https://www.themuse.com/api/public/jobs`
- **Params:**
  - `page` — **required** (0-based in practice; 20 results per page)
  - `category` — e.g. `Software Engineering`, `Data Science` (repeatable)
  - `level` — `Entry Level`, `Mid Level`, `Senior Level`, `management`, `Internship` (repeatable)
  - `location` — e.g. `Flexible / Remote`, `Bangalore, India`
  - `company`, `descending=true`, `api_key`
- **Limits:** **500 requests/hour without a key, 3,600/hour with a free key.** Every response has `X-RateLimit-Remaining`, `X-RateLimit-Limit`, `X-RateLimit-Reset` headers.

```bash
curl "https://www.themuse.com/api/public/jobs?page=0&category=Software%20Engineering&level=Entry%20Level&location=Flexible%20%2F%20Remote"
```

**Response shape:**

```json
{
  "page": 0,
  "page_count": 99,
  "items_per_page": 20,
  "total": 2384,
  "results": [
    {
      "id": 15402232,
      "name": "Software Engineer I",
      "type": "external",
      "publication_date": "2026-11-09T22:41:31Z",
      "short_name": "software-engineer-i",
      "contents": "<p>...</p>",
      "locations": [{ "name": "Flexible / Remote" }],
      "categories": [{ "name": "Software Engineering" }],
      "levels": [{ "name": "Entry Level", "short_name": "entry" }],
      "refs": { "landing_page": "https://www.themuse.com/jobs/acme/software-engineer-i" },
      "company": { "id": 11898, "short_name": "acme", "name": "Acme" }
    }
  ]
}
```

**What to expect:** the title is `name` (not `title`); `locations`, `categories` and `levels` are **arrays of objects** — `.map(x => x.name)`.

**Node fetcher:**

```js
// src/services/sources/themuse.js
import { buildUrl, fetchJson } from "../http.js";
import { makeJob, stripHtml } from "../normalize.js";

export async function fetchTheMuse({ category = "Software Engineering", level, location, page = 0 } = {}) {
  const url = buildUrl("https://www.themuse.com/api/public/jobs", {
    page,
    category,
    level,
    location,
    api_key: process.env.THEMUSE_API_KEY,
  });
  const data = await fetchJson(url);

  return (data.results ?? []).map((j) => {
    const locations = j.locations?.map((l) => l.name) ?? [];
    return makeJob({
      source: "themuse",
      externalId: j.id,
      title: j.name,
      company: j.company?.name,
      location: locations.join(" · "),
      remote: locations.some((l) => /remote/i.test(l)),
      level: j.levels?.[0]?.name ?? null,
      description: stripHtml(j.contents),
      skills: j.categories?.map((c) => c.name) ?? [],
      url: j.refs?.landing_page,
      postedAt: j.publication_date,
    });
  });
}
```

---

### 3.7 Greenhouse Job Board API

**What:** Thousands of companies host their careers page on Greenhouse, and **each one has a public JSON feed**. This is the company's *own* data — the cleanest and most up-to-date you can get. Limitation: **one company per call**, and you must know the company's "board token".

- **Docs:** https://developers.greenhouse.io/job-board.html
- **List jobs:** `GET https://boards-api.greenhouse.io/v1/boards/{board_token}/jobs?content=true`
- **One job:** `GET https://boards-api.greenhouse.io/v1/boards/{board_token}/jobs/{job_id}`
- **Find the token:** careers page URL `boards.greenhouse.io/airbnb` or `job-boards.greenhouse.io/airbnb` → token is `airbnb`. An unknown token returns `404`.
- **Auth:** none for reading.

```bash
curl "https://boards-api.greenhouse.io/v1/boards/airbnb/jobs?content=true"
```

**Response shape:**

```json
{
  "jobs": [
    {
      "id": 7012345,
      "internal_job_id": 3456789,
      "title": "Senior Software Engineer, Payments",
      "updated_at": "2026-11-08T14:03:21-05:00",
      "location": { "name": "Bangalore, India" },
      "absolute_url": "https://careers.airbnb.com/positions/7012345",
      "content": "&lt;p&gt;Airbnb was born in 2007...&lt;/p&gt;",
      "departments": [{ "id": 1, "name": "Engineering" }],
      "offices": [{ "id": 2, "name": "Bangalore", "location": "Bangalore, India" }],
      "metadata": []
    }
  ],
  "meta": { "total": 214 }
}
```

**What to expect — gotcha:** `content` is **HTML-escaped** (`&lt;p&gt;` instead of `<p>`). Decode entities first, then strip tags. `metadata` is company-specific custom fields (sometimes salary or remote flags).

**Node fetcher:**

```js
// src/services/sources/greenhouse.js
import { fetchJson } from "../http.js";
import { makeJob, stripHtml } from "../normalize.js";

const decodeEntities = (s = "") =>
  s.replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&quot;/g, '"').replace(/&#39;/g, "'").replace(/&amp;/g, "&");

/** companies: [{ token: "airbnb", name: "Airbnb" }, ...] */
export async function fetchGreenhouse(companies = []) {
  const all = [];
  for (const { token, name } of companies) {
    try {
      const data = await fetchJson(
        `https://boards-api.greenhouse.io/v1/boards/${encodeURIComponent(token)}/jobs?content=true`
      );
      for (const j of data.jobs ?? []) {
        all.push(
          makeJob({
            source: "greenhouse",
            externalId: `${token}:${j.id}`, // ids are per-company, so prefix them
            title: j.title,
            company: name ?? token,
            location: j.location?.name ?? "",
            remote: /remote/i.test(j.location?.name ?? ""),
            description: stripHtml(decodeEntities(j.content)),
            skills: j.departments?.map((d) => d.name) ?? [],
            url: j.absolute_url,
            postedAt: j.updated_at,
          })
        );
      }
    } catch (err) {
      // one bad token shouldn't stop the other companies
      console.error(`[greenhouse] ${token}: ${err.message}`);
    }
    await new Promise((r) => setTimeout(r, 500));
  }
  return all;
}
```

---

### 3.8 Lever Postings API

**What:** Same idea as Greenhouse, for companies whose careers page runs on Lever.

- **Docs:** https://github.com/lever/postings-api
- **Endpoint:** `GET https://api.lever.co/v0/postings/{company}?mode=json` (EU companies: `api.eu.lever.co`)
- **Params:** `mode=json` (always), `skip`, `limit`, and filters `location`, `commitment`, `team`, `department`, `level` (case-sensitive)
- **Find the name:** `jobs.lever.co/leverdemo` → `leverdemo`
- **Auth:** none for reading.

```bash
curl "https://api.lever.co/v0/postings/leverdemo?mode=json&limit=5"
```

**Response shape** — a **plain array** (no wrapper object):

```json
[
  {
    "id": "5ac21346-8e0c-4494-8e7a-3eb92ff77902",
    "text": "Backend Engineer",
    "categories": {
      "location": "Pune, India",
      "commitment": "Full-time",
      "team": "Engineering",
      "department": "Product",
      "allLocations": ["Pune, India", "Remote - India"]
    },
    "country": "IN",
    "workplaceType": "hybrid",
    "description": "<div>...</div>",
    "descriptionPlain": "We are looking for...",
    "lists": [{ "text": "Requirements", "content": "<li>3+ years Node.js</li>" }],
    "additionalPlain": "Benefits...",
    "hostedUrl": "https://jobs.lever.co/leverdemo/5ac21346-...",
    "applyUrl": "https://jobs.lever.co/leverdemo/5ac21346-.../apply",
    "createdAt": 1794200000000,
    "salaryRange": { "min": 1800000, "max": 2600000, "currency": "INR", "interval": "per-year-salary" }
  }
]
```

**What to expect:** title is `text`; `createdAt` is in **milliseconds**; `workplaceType` is `remote` / `hybrid` / `on-site` / `unspecified`; `lists` holds the requirements bullets (great for skill extraction); `salaryRange` only sometimes.

**Node fetcher:**

```js
// src/services/sources/lever.js
import { fetchJson } from "../http.js";
import { makeJob, stripHtml } from "../normalize.js";

/** companies: [{ slug: "leverdemo", name: "Lever Demo", eu: false }, ...] */
export async function fetchLever(companies = []) {
  const all = [];
  for (const { slug, name, eu } of companies) {
    const host = eu ? "api.eu.lever.co" : "api.lever.co";
    try {
      const postings = await fetchJson(`https://${host}/v0/postings/${encodeURIComponent(slug)}?mode=json`);
      for (const p of postings) {
        const requirements = (p.lists ?? [])
          .map((l) => `${l.text}:\n${stripHtml(l.content)}`)
          .join("\n\n");
        all.push(
          makeJob({
            source: "lever",
            externalId: p.id,
            title: p.text,
            company: name ?? slug,
            location: p.categories?.location ?? "",
            remote: p.workplaceType === "remote",
            type: p.categories?.commitment ?? null,
            salaryMin: p.salaryRange?.min ?? null,
            salaryMax: p.salaryRange?.max ?? null,
            salaryCurrency: p.salaryRange?.currency ?? null,
            description: [p.descriptionPlain, requirements].filter(Boolean).join("\n\n"),
            skills: [p.categories?.team].filter(Boolean),
            url: p.hostedUrl,
            postedAt: p.createdAt, // milliseconds
          })
        );
      }
    } catch (err) {
      console.error(`[lever] ${slug}: ${err.message}`);
    }
    await new Promise((r) => setTimeout(r, 500));
  }
  return all;
}
```

> **Tip:** keep the Greenhouse/Lever company list in a config file (e.g. `src/config/companies.js`) or later in a DB table, so you can add companies without touching fetcher code.

---

## 4. Free-key APIs

### 4.1 Adzuna (best for India)

**What:** A large aggregator with **keyword + location search** across 16+ countries, including **India (`in`)**, plus salary data and analytics endpoints. The best free option for "React jobs in Bangalore".

- **Docs:** https://developer.adzuna.com/overview · interactive: https://developer.adzuna.com/activedocs
- **Sign up:** https://developer.adzuna.com/signup → you get `app_id` + `app_key`
- **Search endpoint:** `GET https://api.adzuna.com/v1/api/jobs/{country}/search/{page}`
- **Params:**
  - `app_id`, `app_key` — **required**
  - `what` (keywords), `what_exclude`, `where` (location), `results_per_page` (≤ 50)
  - `sort_by` (`date`, `salary`, `relevance`), `max_days_old`
  - `salary_min`, `full_time=1`, `permanent=1`, `category`
- **Other endpoints:** `/jobs/{country}/categories`, `/histogram` (salary distribution), `/top_companies`, `/geodata` (counts by location), `/history` (salary over time)
- **Free limits:** **25 calls/minute, 250/day, 1,000/week, 2,500/month**
- **Terms:** free self-serve for personal/learning projects. Commercial, government and academic organisations get a 14-day trial, then may need a licence.

```bash
curl -H "Accept: application/json" \
  "https://api.adzuna.com/v1/api/jobs/in/search/1?app_id=YOUR_ID&app_key=YOUR_KEY&what=react%20developer&where=bangalore&results_per_page=20&sort_by=date"
```

**Response shape:**

```json
{
  "__CLASS__": "Adzuna::API::Response::JobSearchResults",
  "count": 3412,
  "mean": 1150000,
  "results": [
    {
      "id": "4970123456",
      "title": "React Developer",
      "description": "We are looking for a React developer with 3+ years of experience in ...",
      "created": "2026-11-10T06:21:44Z",
      "redirect_url": "https://www.adzuna.in/land/ad/4970123456?...",
      "company": { "display_name": "Acme Technologies" },
      "location": { "display_name": "Bangalore, Karnataka", "area": ["India", "Karnataka", "Bangalore"] },
      "category": { "label": "IT Jobs", "tag": "it-jobs" },
      "salary_min": 800000,
      "salary_max": 1400000,
      "salary_is_predicted": "1",
      "contract_time": "full_time",
      "contract_type": "permanent",
      "latitude": 12.97,
      "longitude": 77.59
    }
  ]
}
```

**What to expect:**
- `description` is a **snippet (~250 chars)**, not the full text. For AI matching you'd only have the snippet.
- `salary_is_predicted: "1"` means Adzuna **estimated** the salary — label it "estimated" in the UI.
- Salaries are in the **country's currency** (INR for `in`), per year.
- `contract_time` / `contract_type` are often missing.
- `count` = total matches; `mean` = average salary for the search.

**Node fetcher:**

```js
// src/services/sources/adzuna.js
import { buildUrl, fetchJson } from "../http.js";
import { makeJob } from "../normalize.js";

const CURRENCY = { in: "INR", gb: "GBP", us: "USD", ca: "CAD", au: "AUD", de: "EUR", fr: "EUR" };
const TIME = { full_time: "Full-time", part_time: "Part-time" };

export async function fetchAdzuna({ country = "in", what, where, page = 1, resultsPerPage = 50, maxDaysOld = 7 } = {}) {
  const { ADZUNA_APP_ID, ADZUNA_APP_KEY } = process.env;
  if (!ADZUNA_APP_ID || !ADZUNA_APP_KEY) throw new Error("Adzuna keys missing in .env");

  const url = buildUrl(`https://api.adzuna.com/v1/api/jobs/${country}/search/${page}`, {
    app_id: ADZUNA_APP_ID,
    app_key: ADZUNA_APP_KEY,
    what,
    where,
    results_per_page: resultsPerPage,
    max_days_old: maxDaysOld,
    sort_by: "date",
  });
  const data = await fetchJson(url);

  return (data.results ?? []).map((j) =>
    makeJob({
      source: "adzuna",
      externalId: j.id,
      title: j.title,
      company: j.company?.display_name,
      location: j.location?.display_name ?? "",
      remote: /remote|work from home/i.test(`${j.title} ${j.description}`),
      type: TIME[j.contract_time] ?? null,
      salaryMin: j.salary_min ?? null,
      salaryMax: j.salary_max ?? null,
      salaryCurrency: j.salary_min ? CURRENCY[country] ?? null : null,
      salaryPeriod: j.salary_min ? "year" : null,
      salaryText: j.salary_is_predicted === "1" ? "Estimated" : null,
      description: j.description,
      descriptionIsSnippet: true,
      skills: [j.category?.label].filter(Boolean),
      url: j.redirect_url,
      postedAt: j.created,
    })
  );
}
```

**Budget math:** 2,500 calls/month ≈ 80/day. Example plan: 5 searches (`react`, `node`, `python`, `data analyst`, `java`) × 2 pages × 4 runs/day = **40 calls/day**. Safe.

---

### 4.2 Jooble

**What:** A big aggregator (60+ countries, India included) with a **genuinely free** API. It's a `POST` request.

- **Get a key:** fill in the form at https://jooble.org/api/about with your project details; the key arrives **by email**. No self-serve dashboard.
- **Endpoint:** `POST https://jooble.org/api/{YOUR_KEY}` — the key is **in the URL**, so keep it server-side and never log the URL.
- **Body (JSON):** `keywords` and `location` are the core inputs. Other optional fields (like `page`) may be accepted — check the docs that come with your key.
- **Limits:** set per key; no public numbers, no paid tiers. Volume changes are arranged with Jooble directly.
- **Catches:** results are **snippets**, `salary` is free text, `link` goes **through Jooble**, and the same job can appear more than once.

```bash
curl -X POST "https://jooble.org/api/YOUR_KEY" \
  -H "Content-Type: application/json" \
  -d '{"keywords":"node.js developer","location":"Pune"}'
```

**Response shape:**

```json
{
  "totalCount": 812,
  "jobs": [
    {
      "id": -2398471123456789,
      "title": "Node.js Developer",
      "location": "Pune, Maharashtra",
      "snippet": "&nbsp;...experience with <b>Node.js</b>, Express and MongoDB...&nbsp;",
      "salary": "₹6,00,000 - ₹10,00,000 a year",
      "source": "naukri.com",
      "type": "Full-time",
      "link": "https://jooble.org/desc/-2398471123456789?...",
      "company": "Acme Pvt Ltd",
      "updated": "2026-11-11T00:00:00.0000000"
    }
  ]
}
```

**What to expect:** `snippet` contains `<b>` highlight tags and `&nbsp;` — strip them. `company` may be missing — verify against a live response.

**Node fetcher:**

```js
// src/services/sources/jooble.js
import { fetchJson } from "../http.js";
import { makeJob, stripHtml } from "../normalize.js";

export async function fetchJooble({ keywords, location, page = 1 } = {}) {
  const key = process.env.JOOBLE_API_KEY;
  if (!key) throw new Error("JOOBLE_API_KEY missing in .env");

  const data = await fetchJson(`https://jooble.org/api/${key}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ keywords, location, page }),
  });

  return (data.jobs ?? []).map((j) =>
    makeJob({
      source: "jooble",
      externalId: j.id,
      title: stripHtml(j.title),
      company: j.company || "Unknown",
      location: j.location,
      remote: /remote/i.test(`${j.title} ${j.location}`),
      type: j.type || null,
      salaryText: j.salary || null,
      description: stripHtml(j.snippet),
      descriptionIsSnippet: true,
      url: j.link,
      postedAt: j.updated,
    })
  );
}
```

---

### 4.3 JSearch (RapidAPI / OpenWeb Ninja)

**What:** Searches **Google for Jobs**, which collects listings from LinkedIn, Indeed, Glassdoor, Naukri, company sites and more. **Widest coverage** and the **legal** way to get LinkedIn/Indeed-type jobs (we never scrape those directly). Downside: a **tiny free quota**.

- **Run by:** OpenWeb Ninja. Sold on **RapidAPI** and on OpenWeb Ninja's own portal (https://www.openwebninja.com/api/jsearch).
- **Get a key (RapidAPI):** make a RapidAPI account → open the JSearch listing → subscribe to the free **Basic** plan (no card).
- **Free limit:** **200 requests/month**, a **hard cap** — once used up, calls are refused until it resets.
- **Endpoint:** `GET https://jsearch.p.rapidapi.com/search`
- **Headers (required):** `X-RapidAPI-Key: <key>` and `X-RapidAPI-Host: jsearch.p.rapidapi.com`
  (Direct OpenWeb Ninja keys use an `x-api-key` header and a different base URL — see their portal.)
- **Params:**
  - `query` — natural language, location included: `node developer in Pune, India`
  - `page`, `num_pages` — **each extra page counts as another request**
  - `country` — e.g. `in`
  - `date_posted` — `all`, `today`, `3days`, `week`, `month`
  - `employment_types` — `FULLTIME,CONTRACTOR,PARTTIME,INTERN`
  - remote filter — `work_from_home=true` (older docs call it `remote_jobs_only`)
- **Other endpoints:** `/job-details?job_id=...`, `/estimated-salary?job_title=...&location=...`

```bash
curl "https://jsearch.p.rapidapi.com/search?query=react%20developer%20in%20bangalore&country=in&page=1&num_pages=1&date_posted=week" \
  -H "X-RapidAPI-Key: YOUR_KEY" \
  -H "X-RapidAPI-Host: jsearch.p.rapidapi.com"
```

**Response shape:**

```json
{
  "status": "OK",
  "request_id": "a1b2c3...",
  "parameters": { "query": "react developer in bangalore", "page": 1, "num_pages": 1 },
  "data": [
    {
      "job_id": "x9Yh3kL...==",
      "job_title": "React.js Developer",
      "employer_name": "Acme Technologies",
      "employer_logo": "https://...",
      "job_publisher": "LinkedIn",
      "job_employment_type": "FULLTIME",
      "job_apply_link": "https://www.linkedin.com/jobs/view/...",
      "job_description": "Full description text, plain...",
      "job_is_remote": false,
      "job_city": "Bengaluru",
      "job_state": "Karnataka",
      "job_country": "IN",
      "job_posted_at_datetime_utc": "2026-11-09T00:00:00.000Z",
      "job_min_salary": null,
      "job_max_salary": null,
      "job_salary_period": null,
      "job_highlights": {
        "Qualifications": ["3+ years with React", "Strong JavaScript/TypeScript"],
        "Responsibilities": ["Build reusable components", "..."],
        "Benefits": ["Health insurance"]
      }
    }
  ]
}
```

**What to expect:**
- **Full description** (plain text) — great for AI matching.
- `job_highlights.Qualifications` is a ready-made list of requirements — perfect input for skill extraction in Phase 4.
- Salary is usually `null` for India.
- `job_publisher` tells you the original site — show it ("via LinkedIn").
- 10 jobs per page.

**Node fetcher:**

```js
// src/services/sources/jsearch.js
import { buildUrl, fetchJson } from "../http.js";
import { makeJob } from "../normalize.js";

const TYPES = { FULLTIME: "Full-time", PARTTIME: "Part-time", CONTRACTOR: "Contract", INTERN: "Internship" };

export async function fetchJSearch({ query, country = "in", datePosted = "week", page = 1 } = {}) {
  const key = process.env.RAPIDAPI_KEY;
  if (!key) throw new Error("RAPIDAPI_KEY missing in .env");

  const url = buildUrl("https://jsearch.p.rapidapi.com/search", {
    query,
    country,
    date_posted: datePosted,
    page,
    num_pages: 1, // keep at 1 — each page costs a request
  });
  const data = await fetchJson(url, {
    headers: { "X-RapidAPI-Key": key, "X-RapidAPI-Host": "jsearch.p.rapidapi.com" },
  });

  return (data.data ?? []).map((j) =>
    makeJob({
      source: "jsearch",
      externalId: j.job_id,
      title: j.job_title,
      company: j.employer_name,
      companyLogo: j.employer_logo,
      location: [j.job_city, j.job_state, j.job_country].filter(Boolean).join(", "),
      remote: j.job_is_remote,
      type: TYPES[j.job_employment_type] ?? j.job_employment_type,
      salaryMin: j.job_min_salary,
      salaryMax: j.job_max_salary,
      salaryPeriod: j.job_salary_period?.toLowerCase() ?? null,
      description: j.job_description,
      skills: j.job_highlights?.Qualifications ?? [],
      url: j.job_apply_link,
      postedAt: j.job_posted_at_datetime_utc,
    })
  );
}
```

**Budget math:** 200/month ≈ 6/day. Example: 3 queries × 1 page × **once a day** = 90/month. Leaves room for testing.

---

## 5. Others you might hear about

| API | Why it's not in the main list |
| --- | --- |
| **USAJOBS** (`data.usajobs.gov`) | Free with a key, but **US federal government jobs only**. |
| **Careerjet** | Free "publisher" API built for showing their listings with revenue share — needs an affiliate id, more paperwork than value for us. |
| **RemoteJobs.org** (`remotejobs.org/api/v1/jobs`) | New free no-key remote feed with `category`, `limit`, `offset` and rate-limit headers. Worth testing later. |
| **Ashby** (`api.ashbyhq.com`) | Per-company public job boards like Greenhouse/Lever. Add if a company you like uses Ashby. |
| **JobsPipe, APIJobs, Job Postings API** | Commercial APIs with free **trial** credits — fine to experiment, not a long-term free source. |
| **LinkedIn, Indeed, Glassdoor, Naukri** | **No open public job-search API.** Scraping them breaks their terms of service and gets you blocked. Use JSearch for that coverage. |

---

## 6. Normalizing everything into one job shape

Every fetcher above returns objects built by `makeJob()`, so the rest of the app only ever sees **one shape**:

```js
{
  source: "adzuna",
  externalId: "4970123456",
  title: "React Developer",
  company: "Acme Technologies",
  companyLogo: null,
  location: "Bangalore, Karnataka",
  remote: false,
  type: "Full-time",
  level: null,
  salaryMin: 800000,
  salaryMax: 1400000,
  salaryCurrency: "INR",
  salaryPeriod: "year",
  salaryText: "Estimated",
  description: "We are looking for a React developer...",
  descriptionIsSnippet: true,
  skills: ["IT Jobs"],
  url: "https://www.adzuna.in/land/ad/4970123456?...",
  postedAt: "2026-11-10T06:21:44.000Z"
}
```

### Field mapping cheat-sheet

| Our field | Remotive | RemoteOK | Himalayas | Jobicy | The Muse | Greenhouse | Lever | Adzuna | Jooble | JSearch |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `externalId` | `id` | `id` | `guid` | `id` | `id` | `token:id` | `id` | `id` | `id` | `job_id` |
| `title` | `title` | `position` | `title` | `jobTitle` | `name` | `title` | `text` | `title` | `title` | `job_title` |
| `company` | `company_name` | `company` | `companyName` | `companyName` | `company.name` | *config* | *config* | `company.display_name` | `company` | `employer_name` |
| `location` | `candidate_required_location` | `location` | `locationRestrictions` | `jobGeo` | `locations[].name` | `location.name` | `categories.location` | `location.display_name` | `location` | `job_city`+`job_country` |
| `type` | `job_type` | — | `employmentType` | `jobType` | — | — | `categories.commitment` | `contract_time` | `type` | `job_employment_type` |
| `level` | — | — | `seniority` | `jobLevel` | `levels[].name` | — | — | — | — | — |
| `salary` | `salary` (text) | `salary_min/max` | `minSalary/maxSalary` | `salaryMin/Max` | — | — | `salaryRange` | `salary_min/max` | `salary` (text) | `job_min/max_salary` |
| `description` | `description` | `description` | `description` | `jobDescription` | `contents` | `content` (escaped) | `descriptionPlain` | `description` (snippet) | `snippet` | `job_description` |
| `url` | `url` | `url` | `applicationLink` | `url` | `refs.landing_page` | `absolute_url` | `hostedUrl` | `redirect_url` | `link` | `job_apply_link` |
| `postedAt` | `publication_date` | `date` | `pubDate` (s) | `pubDate` | `publication_date` | `updated_at` | `createdAt` (ms) | `created` | `updated` | `job_posted_at_datetime_utc` |

**Not provided by the APIs:** our `match` score (always computed by our code in Phase 4), and for most sources `level` and real `skills` (the Phase 4 AI step extracts them from `description`).

**Frontend compatibility:** `frontend/src/data/jobs.js` uses `{ id, title, company, location, experience, type, level, match, description, skills[], posted }`. When `GET /api/jobs` returns rows from the DB, map `postedAt` → `posted` (e.g. "2 days ago") and the DB primary key → `id`.

---

## 7. Wiring it into Express

### 7.1 Run all sources together — `src/services/importJobs.js`

```js
// src/services/importJobs.js
import { fetchRemoteOK } from "./sources/remoteok.js";
import { fetchHimalayas } from "./sources/himalayas.js";
import { fetchJobicy } from "./sources/jobicy.js";
import { fetchGreenhouse } from "./sources/greenhouse.js";
import { fetchLever } from "./sources/lever.js";
import { fetchAdzuna } from "./sources/adzuna.js";

const GREENHOUSE_COMPANIES = [{ token: "airbnb", name: "Airbnb" }];
const LEVER_COMPANIES = [{ slug: "leverdemo", name: "Lever Demo" }];

// Each entry: a name (for logs) + a function that returns normalized jobs.
const SOURCES = [
  { name: "remoteok", run: () => fetchRemoteOK({ tags: ["javascript"] }) },
  { name: "himalayas", run: () => fetchHimalayas({ maxPages: 3 }) },
  { name: "jobicy", run: () => fetchJobicy({ industry: "engineering" }) },
  { name: "greenhouse", run: () => fetchGreenhouse(GREENHOUSE_COMPANIES) },
  { name: "lever", run: () => fetchLever(LEVER_COMPANIES) },
  { name: "adzuna", run: () => fetchAdzuna({ country: "in", what: "react developer" }) },
];

export async function importAllJobs() {
  // allSettled = run all in parallel, and one failure doesn't cancel the rest
  const results = await Promise.allSettled(SOURCES.map((s) => s.run()));

  const jobs = [];
  results.forEach((r, i) => {
    const { name } = SOURCES[i];
    if (r.status === "fulfilled") {
      console.log(`[import] ${name}: ${r.value.length} jobs`);
      jobs.push(...r.value);
    } else {
      console.error(`[import] ${name} failed: ${r.reason.message}`);
    }
  });

  // De-duplicate by (source, externalId)
  const unique = [...new Map(jobs.map((j) => [`${j.source}:${j.externalId}`, j])).values()];

  // TODO (Phase 1/2): save `unique` to SQL Server with an UPSERT (MERGE) on (source, external_id)
  return unique;
}
```

> **Why `Promise.allSettled` and not `Promise.all`?** With `Promise.all`, if RemoteOK is down, the **whole** import fails and you get zero jobs. `allSettled` waits for everything and tells you which succeeded.

### 7.2 A preview route for learning (dev only)

While you build, a route that calls **one** source and returns the normalized result is the fastest way to see what each API gives you:

```js
// src/controller/jobsController.js
import { fetchRemoteOK } from "../services/sources/remoteok.js";
import { searchHimalayas } from "../services/sources/himalayas.js";
import { fetchAdzuna } from "../services/sources/adzuna.js";

const PREVIEW_SOURCES = {
  remoteok: (q) => fetchRemoteOK({ tags: q.tags ? q.tags.split(",") : [] }),
  himalayas: (q) => searchHimalayas({ q: q.q, country: q.country }),
  adzuna: (q) => fetchAdzuna({ what: q.q, where: q.where }),
};

// GET /api/jobs/preview/:source?q=react
export const previewSource = async (req, res) => {
  const fetcher = PREVIEW_SOURCES[req.params.source];
  if (!fetcher) return res.status(400).json({ error: "Unknown source" });

  const jobs = await fetcher(req.query); // Express 5 forwards thrown errors to the error handler
  res.json({ count: jobs.length, jobs: jobs.slice(0, 10) });
};
```

```js
// src/routes/jobs.js
import { Router } from "express";
import { getAllJobs, previewSource } from "../controller/jobsController.js";

const router = Router();
router.get("/", getAllJobs);

if (process.env.NODE_ENV !== "production") {
  router.get("/preview/:source", previewSource);
}

export default router;
```

Try it:

```bash
cd jobs_api
npm run dev
# then in another terminal or the browser:
curl "http://localhost:4000/api/jobs/preview/remoteok?tags=node"
curl "http://localhost:4000/api/jobs/preview/himalayas?q=react&country=IN"
```

> ⚠️ **Dev only.** This route calls the external API on every request — exactly what the golden rule forbids in production. That's why it's switched off when `NODE_ENV=production`.

> **Express 5 note:** in Express 5, if an `async` handler throws, the error goes to our error handler in `app.js` automatically. In Express 4 you'd need `try/catch` + `next(err)` in every handler.

---

## 8. Fetching on a schedule with `node-cron`

```bash
cd jobs_api
npm install node-cron
```

```js
// src/jobs/scheduler.js
import cron from "node-cron";
import { importAllJobs } from "../services/importJobs.js";

let running = false;

async function runImport() {
  if (running) return; // don't start a second import while one is still running
  running = true;
  const started = Date.now();
  try {
    const jobs = await importAllJobs();
    console.log(`[cron] imported ${jobs.length} jobs in ${Date.now() - started} ms`);
  } catch (err) {
    console.error("[cron] import failed:", err);
  } finally {
    running = false;
  }
}

export function startScheduler() {
  // "minute hour day month weekday" → minute 0 of every 6th hour
  cron.schedule("0 */6 * * *", runImport, { timezone: "Asia/Kolkata" });
  console.log("[cron] job import scheduled every 6 hours");
}
```

```js
// src/server.js — add these lines
import { startScheduler } from "./jobs/scheduler.js";
// ...after app.listen(...)
startScheduler();
```

**Why every 6 hours?** Remotive asks for ≤ 4 calls/day, Himalayas only refreshes daily, and Jobicy wants ≤ once/hour. Six hours keeps every provider happy and still feels fresh. For JSearch, use a **separate daily** schedule (`"0 9 * * *"`) because of its 200/month cap.

---

## 9. Error handling, retries and rate limits

| Status | Meaning | What our code does |
| --- | --- | --- |
| `200` | OK | Parse JSON |
| `400` | Bad params (e.g. expired Jobicy cursor) | Throw — fix the params, start a fresh traversal |
| `401` / `403` | Wrong/missing key, or (The Muse) rate limit hit | Throw — check `.env`; for The Muse wait an hour |
| `404` | Wrong company token / endpoint | Throw — log which company |
| `410` | Job closed (Himalayas single-job check) | Mark the job closed in the DB |
| `429` | Too many requests | `fetchJson` waits `Retry-After` seconds, retries once |
| `5xx` | Provider is down | Retry once, then skip this source for this run |

**Good habits:**
- **Timeouts** on every request (`AbortSignal.timeout`) — otherwise one hanging API can freeze the cron job.
- **Delay between pages** (500–1000 ms) for no-key APIs. They're free because people are polite.
- **Log counts per source** each run. If a source suddenly returns 0, you'll notice (like Remotive's feed shrinking).
- **Read rate-limit headers** where available (`X-RateLimit-Remaining` on The Muse, RemoteJobs.org) and stop early when low.

---

## 10. Cleaning HTML descriptions

Most APIs return the description as **HTML**. Two different needs:

1. **For the job card / LLM:** plain text → use `stripHtml()` from `normalize.js`.
2. **For showing the formatted description in `JobDetails`:** keep the HTML but **sanitize** it first. Raw HTML from a third party can contain `<script>` or `onclick=` and attack your users (this is called **XSS — cross-site scripting**).

```bash
npm install sanitize-html
```

```js
import sanitizeHtml from "sanitize-html";

const safeHtml = sanitizeHtml(rawHtml, {
  allowedTags: ["p", "br", "ul", "ol", "li", "strong", "b", "em", "i", "h2", "h3", "h4", "a"],
  allowedAttributes: { a: ["href"] },
});
```

Sanitize **in Node before saving** to the DB. Then React can render it with `dangerouslySetInnerHTML` knowing it's already clean. Never put unsanitized HTML from an API into the page.

---

## 11. Which APIs should we use?

**Recommended order for NextRole.ai:**

1. **RemoteOK + Himalayas + Jobicy** — no keys, full descriptions, structured data. Build the whole pipeline (fetch → normalize → dedupe → save → serve) with these first.
2. **Greenhouse + Lever** — add 10–20 companies you'd actually like to work at. Best data quality.
3. **Adzuna (`country=in`)** — for location searches in India (Bangalore, Pune, Hyderabad…). Remember: snippets only.
4. **JSearch** — once a day, a few targeted queries, for LinkedIn/Naukri-type coverage.
5. **Remotive** — keep the Python prototype as a learning example, but don't depend on its tiny feed.

**For the AI match (Phase 4):** prefer sources with **full descriptions** (RemoteOK, Himalayas, Jobicy, Greenhouse, Lever, JSearch). For snippet-only sources (Adzuna, Jooble), show the job but label the match as "based on a short summary", or skip AI matching for them.

---

## 12. Checklist before going live

- [ ] All keys are in `jobs_api/.env`, `.env` is in `.gitignore`, `.env.example` has empty values
- [ ] No key ever reaches React or appears in logs
- [ ] External APIs are called **only** by the cron job, never per user request
- [ ] Preview route is disabled in production
- [ ] Every job card shows **"via {source}"** and links to the original listing (`url`)
- [ ] Himalayas Apply buttons use `applicationLink`; Himalayas jobs are not re-published as `JobPosting` structured data
- [ ] Jobs are de-duplicated by `(source, externalId)` with an UPSERT
- [ ] Old/closed jobs are marked unavailable (Jobicy terms) or removed after N days
- [ ] HTML descriptions are sanitized before saving
- [ ] Estimated salaries (Adzuna `salary_is_predicted`) are labeled as estimates
- [ ] Each source's docs re-checked for current limits

---

## Sources

- Remotive API: https://github.com/remotive-com/remote-jobs-api
- RemoteOK feed: https://remoteok.com/api
- Himalayas API docs: https://himalayas.app/docs/remote-jobs-api
- Jobicy API docs: https://jobicy.com/jobs-rss-feed
- Arbeitnow API: https://www.arbeitnow.com/blog/job-board-api
- The Muse API v2: https://www.themuse.com/developers/api/v2
- Greenhouse Job Board API: https://developers.greenhouse.io/job-board.html
- Lever Postings API: https://github.com/lever/postings-api
- Adzuna API: https://developer.adzuna.com/docs/search
- Jooble API: https://jooble.org/api/about
- JSearch: https://www.openwebninja.com/api/jsearch
- 2026 free job API roundup (limits and catches): https://jobspipe.dev/free-jobs-api

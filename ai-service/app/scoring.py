"""Step 2 of the pipeline: SCORE, in plain code.

Why not ask the LLM for "a score from 0 to 100"? Ask twice and you get two
different numbers, and you can't explain where either came from. Here the
score is a formula, so the same input always gives the same number, and you
can unit-test it.

Formula:
- each required skill weighs 2, each nice-to-have weighs 1
- skill_score = matched weight / total weight
- if the job wants more years than the profile has, take off 10 points per
  missing year (at most 30)
"""

from .schemas import JobExtraction, MatchFacts, ProfileExtraction
from .skills import dedupe, normalize

REQUIRED_WEIGHT = 2
NICE_WEIGHT = 1
PENALTY_PER_MISSING_YEAR = 10
MAX_EXPERIENCE_PENALTY = 30


def score(profile: ProfileExtraction, job: JobExtraction) -> MatchFacts:
    have = {normalize(s) for s in profile.skills}

    required = dedupe(job.required_skills)
    required_keys = {normalize(s) for s in required}
    # A skill listed as both required and nice-to-have counts once, as required.
    nice = [s for s in dedupe(job.nice_to_have_skills) if normalize(s) not in required_keys]

    matching = [s for s in required if normalize(s) in have]
    missing = [s for s in required if normalize(s) not in have]
    nice_matched = [s for s in nice if normalize(s) in have]

    total = REQUIRED_WEIGHT * len(required) + NICE_WEIGHT * len(nice)
    got = REQUIRED_WEIGHT * len(matching) + NICE_WEIGHT * len(nice_matched)
    skill_score = 100 * got / total if total else 0

    gap = None
    penalty = 0
    if job.min_years_experience is not None and profile.years_experience is not None:
        gap = max(0.0, job.min_years_experience - profile.years_experience)
        penalty = min(MAX_EXPERIENCE_PENALTY, PENALTY_PER_MISSING_YEAR * gap)

    return MatchFacts(
        match=max(0, min(100, round(skill_score - penalty))),
        matching_skills=matching + nice_matched,
        missing_skills=missing,
        nice_to_have_matched=nice_matched,
        experience_gap_years=gap,
    )

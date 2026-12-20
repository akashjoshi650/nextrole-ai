from app.schemas import JobExtraction, ProfileExtraction
from app.scoring import score
from app.skills import normalize


def test_aliases_match():
    assert normalize(" ReactJS ") == "react"
    assert normalize("Node") == normalize("node.js")
    assert normalize("Postgres") == "postgresql"


def test_full_match_is_100():
    p = ProfileExtraction(skills=["Python", "FastAPI"], years_experience=3)
    j = JobExtraction(required_skills=["python", "fastapi"], min_years_experience=2)
    facts = score(p, j)
    assert facts.match == 100
    assert facts.missing_skills == []


def test_required_weighs_more_than_nice_to_have():
    p = ProfileExtraction(skills=["Python"])
    # 1 required matched (2) + 1 nice missing (1) -> 2/3
    assert score(p, JobExtraction(required_skills=["Python"], nice_to_have_skills=["Docker"])).match == 67
    # 1 required missing (2) + 1 nice matched (1) -> 1/3
    assert score(p, JobExtraction(required_skills=["Docker"], nice_to_have_skills=["Python"])).match == 33


def test_experience_gap_penalty_is_capped():
    p = ProfileExtraction(skills=["Python"], years_experience=1)
    facts = score(p, JobExtraction(required_skills=["Python"], min_years_experience=10))
    assert facts.experience_gap_years == 9
    assert facts.match == 70  # 100 - 30 cap


def test_skill_in_both_lists_counts_once():
    p = ProfileExtraction(skills=["Python"])
    facts = score(p, JobExtraction(required_skills=["Python"], nice_to_have_skills=["python"]))
    assert facts.match == 100
    assert facts.matching_skills == ["Python"]


def test_no_skills_extracted_gives_zero_not_crash():
    assert score(ProfileExtraction(), JobExtraction()).match == 0

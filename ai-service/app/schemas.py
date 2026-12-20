"""Pydantic models: the "contracts" of the AI service.

Two kinds of models live here:

1. API models (`AnalyzeRequest`, `AnalyzeResponse`): what Node sends us and
   what we send back. The response uses camelCase field names
   (`matchingSkills`, `missingSkills`) because that is the shape the React
   `JobDetails` component already uses.

2. LLM output models (`ProfileExtraction`, `JobExtraction`, `Explanation`):
   what we ask the LLM to return as JSON. Pydantic checks every field, so a
   model that answers with the wrong shape is caught here instead of crashing
   somewhere later.
"""

from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel


class CamelModel(BaseModel):
    """Accepts and returns camelCase JSON, keeps snake_case in Python."""

    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)


# ---------- API: request ----------


class Profile(CamelModel):
    """What we know about the user. Matches the Profile page fields."""

    about: str = Field("", description="The 'about me / career goals' text")
    skills: list[str] = Field(default_factory=list, description="Skills typed by the user")
    resume_text: str = Field("", description="Plain text extracted from the resume")


class Job(CamelModel):
    """One job, in the shape the Node API will store."""

    id: str | int | None = None
    title: str
    company: str = ""
    location: str = ""
    description: str = Field("", description="May be HTML; we strip tags before using it")
    skills: list[str] = Field(default_factory=list, description="Tags from the job API, if any")


class AnalyzeRequest(CamelModel):
    profile: Profile
    job: Job


# ---------- LLM outputs ----------


class ProfileExtraction(BaseModel):
    skills: list[str] = Field(default_factory=list)
    years_experience: float | None = None
    roles: list[str] = Field(default_factory=list)
    goals: list[str] = Field(default_factory=list)


class JobExtraction(BaseModel):
    required_skills: list[str] = Field(default_factory=list)
    nice_to_have_skills: list[str] = Field(default_factory=list)
    min_years_experience: float | None = None
    level: str | None = None


class Explanation(BaseModel):
    summary: str
    reasons: list[str] = Field(default_factory=list, max_length=5)


# ---------- API: response ----------


class MatchFacts(CamelModel):
    """The numbers our code computed. These never come from the LLM."""

    match: int = Field(ge=0, le=100)
    matching_skills: list[str]
    missing_skills: list[str]
    nice_to_have_matched: list[str]
    experience_gap_years: float | None = None


class AnalyzeResponse(MatchFacts):
    summary: str
    reasons: list[str]
    model: str

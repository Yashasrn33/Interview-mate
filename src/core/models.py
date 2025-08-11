"""
Data models for the Interview Generation Engine
"""
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
from enum import Enum


class ExperienceLevel(str, Enum):
    ENTRY = "Entry-level"
    MID = "Mid-level (3-5 years)"
    SENIOR = "Senior (5+ years)"
    LEAD = "Lead/Principal (8+ years)"
    EXECUTIVE = "Executive/Director (10+ years)"


class QuestionType(str, Enum):
    BEHAVIORAL = "Behavioral"
    TECHNICAL = "Technical"
    CODING = "Coding"
    SYSTEM_DESIGN = "System Design"


class Difficulty(str, Enum):
    EASY = "Easy"
    MEDIUM = "Medium"
    HARD = "Hard"


class EvaluationRubric(BaseModel):
    excellent_answer: str = Field(description="Criteria for 5/5 answer")
    good_answer: str = Field(description="Criteria for 3/5 answer")
    poor_answer: str = Field(description="Criteria for 1/5 answer")


class QuestionMetadata(BaseModel):
    type: QuestionType
    difficulty: Difficulty
    tags: List[str]
    evaluation_rubric: EvaluationRubric


class Question(BaseModel):
    question_id: str
    question_text: str
    source: str = Field(description="Source: Glassdoor, LeetCode, Generated, etc.")
    embedding: Optional[List[float]] = Field(default=None, description="Vector embedding")
    metadata: QuestionMetadata


class SkillGraph(BaseModel):
    """Structured representation of skills organized by category"""
    programming_languages: List[str] = Field(default=[])
    frameworks: List[str] = Field(default=[])
    databases: List[str] = Field(default=[])
    cloud_providers: List[str] = Field(default=[])
    tools_and_platforms: List[str] = Field(default=[])
    methodologies: List[str] = Field(default=[])
    soft_skills: List[str] = Field(default=[])
    other: List[str] = Field(default=[])


class ParsedJobDescription(BaseModel):
    job_title: str
    required_skills: List[str]
    preferred_skills: List[str]
    responsibilities: List[str]
    tools_and_technologies: List[str]
    experience_level: ExperienceLevel
    skill_graph: SkillGraph


class InterviewPackage(BaseModel):
    job_title: str
    total_questions: int
    questions: List[Question]
    metadata: Dict[str, Any] = Field(default_factory=dict)
    generated_at: str = Field(description="ISO timestamp")


class SearchResult(BaseModel):
    question: Question
    relevance_score: float
    match_reason: str = Field(description="Why this question was selected")

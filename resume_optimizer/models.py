from pydantic import BaseModel
from typing import Optional, List
from enum import Enum


class MatchStrength(str, Enum):
    STRONG = "strong"
    WEAK = "weak"
    MISSING = "missing"


class Experience(BaseModel):
    company: str = ""
    role: str = ""
    duration: str = ""
    location: Optional[str] = None
    bullets: List[str] = []


class Project(BaseModel):
    name: str = ""
    description: Optional[str] = None
    technologies: List[str] = []
    bullets: List[str] = []


class Education(BaseModel):
    institution: str = ""
    degree: str = ""
    field: Optional[str] = None
    duration: str = ""


class ResumeData(BaseModel):
    name: str = ""
    email: Optional[str] = None
    phone: Optional[str] = None
    location: Optional[str] = None
    linkedin: Optional[str] = None
    github: Optional[str] = None
    summary: str = ""
    skills: List[str] = []
    experience: List[Experience] = []
    projects: List[Project] = []
    education: List[Education] = []
    certifications: List[str] = []
    achievements: List[str] = []


class JDAnalysis(BaseModel):
    job_title: str = ""
    industry: str = ""
    required_skills: List[str] = []
    preferred_skills: List[str] = []
    tools_technologies: List[str] = []
    responsibilities: List[str] = []
    ats_keywords: List[str] = []


class SkillMatch(BaseModel):
    skill: str
    match_strength: MatchStrength
    score: float
    matched_to: Optional[str] = None


class MatchReport(BaseModel):
    strong_matches: List[SkillMatch] = []
    weak_matches: List[SkillMatch] = []
    missing_skills: List[str] = []
    overall_score: float = 0.0
    coverage_percentage: float = 0.0


class OptimizationResult(BaseModel):
    original_resume: ResumeData
    optimized_resume: ResumeData
    jd_analysis: JDAnalysis
    match_report: MatchReport
    changes_summary: List[str] = []

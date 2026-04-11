"""
AI Job Risk Assessment Engine
Calculates personalized AI displacement risk based on role, skills, and profile data.
"""

from dataclasses import dataclass, field
from typing import Optional

from analyzers import ResumeData, GitHubData, KaggleData
from scoring.engine import HireabilityResult
from .risk_data import (
    ROLE_RISK_PROFILES,
    SKILL_RISK_MODIFIERS,
    EXPERIENCE_RISK_MODIFIERS,
    AI_READINESS_MODIFIERS,
    GITHUB_RISK_MODIFIERS,
    RoleRiskProfile,
)


@dataclass
class RiskResult:
    """Complete AI displacement risk assessment."""
    risk_score: float               # 0-100 (higher = more at risk)
    risk_label: str                 # "Low", "Moderate", "High", "Very High"
    timeline_years: int             # Estimated years before significant impact
    role_profile: RoleRiskProfile   # Base profile for the role
    modifiers_applied: list[str]    # Human-readable list of adjustments
    personalized_tips: list[str]    # Actionable advice to reduce risk
    most_at_risk_tasks: list[str]   # Tasks most likely to be automated
    resilient_tasks: list[str]      # Tasks likely to stay human


def _label_from_score(score: float) -> str:
    if score < 25:
        return "Low"
    elif score < 45:
        return "Moderate"
    elif score < 65:
        return "High"
    else:
        return "Very High"


def _timeline_adjust(base_years: int, score: float, base_risk: float) -> int:
    """Adjust timeline based on how far the personal risk deviates from base."""
    diff = score - base_risk
    if diff > 15:
        return max(base_years - 2, 2)
    elif diff < -15:
        return base_years + 3
    return base_years


def assess_risk(
    hireability: HireabilityResult,
    role: str = "software_engineer",
) -> RiskResult:
    """
    Calculate personalized AI displacement risk.

    Combines:
    - Base role risk profile
    - Skill-based modifiers
    - Experience-based modifiers
    - AI readiness signals
    - GitHub activity signals
    """
    role_key = role.lower().replace(" ", "_").replace("-", "_")
    profile = ROLE_RISK_PROFILES.get(role_key, ROLE_RISK_PROFILES["software_engineer"])

    risk = profile.base_risk
    modifiers = []

    resume = hireability.resume_data or ResumeData()
    github = hireability.github_data or GitHubData(profile_found=False)

    # --- Skill modifiers ---
    skills_lower = {s.lower() for s in resume.skills}
    for skill, mod in SKILL_RISK_MODIFIERS.items():
        if skill in skills_lower:
            risk += mod
            direction = "reduces" if mod < 0 else "increases"
            modifiers.append(f"Knowing {skill} {direction} risk ({mod:+d})")

    # --- Experience modifier ---
    for min_y, max_y, mod in EXPERIENCE_RISK_MODIFIERS:
        if min_y <= resume.experience_years < max_y:
            risk += mod
            if mod != 0:
                modifiers.append(
                    f"{resume.experience_years:.0f} yrs experience ({mod:+d})"
                )
            break

    # --- AI readiness ---
    if resume.ai_tools_mentioned:
        risk += AI_READINESS_MODIFIERS["uses_ai_tools"]
        modifiers.append(
            f"Uses AI tools ({AI_READINESS_MODIFIERS['uses_ai_tools']:+d})"
        )

    modern_ai = {"langchain", "llm", "transformers", "rag", "vector database", "mlops"}
    if skills_lower & modern_ai:
        risk += AI_READINESS_MODIFIERS["modern_ai_stack"]
        modifiers.append(
            f"Modern AI stack skills ({AI_READINESS_MODIFIERS['modern_ai_stack']:+d})"
        )
    elif not resume.ai_tools_mentioned and not (skills_lower & modern_ai):
        risk += AI_READINESS_MODIFIERS["no_ai_awareness"]
        modifiers.append(
            f"No AI tool/stack awareness ({AI_READINESS_MODIFIERS['no_ai_awareness']:+d})"
        )

    # --- GitHub signals ---
    if github.profile_found:
        if github.commit_frequency in ("daily", "weekly"):
            risk += GITHUB_RISK_MODIFIERS["active_oss"]
            modifiers.append(
                f"Active open-source contributor ({GITHUB_RISK_MODIFIERS['active_oss']:+d})"
            )
        ai_langs = {"python", "jupyter notebook"}
        if any(l.lower() in ai_langs for l in github.languages) and github.total_stars >= 10:
            risk += GITHUB_RISK_MODIFIERS["ai_repos"]
            modifiers.append(
                f"AI-related GitHub projects ({GITHUB_RISK_MODIFIERS['ai_repos']:+d})"
            )
    else:
        risk += GITHUB_RISK_MODIFIERS["no_github"]
        modifiers.append(
            f"No GitHub presence ({GITHUB_RISK_MODIFIERS['no_github']:+d})"
        )

    # --- Hireability score as a general resilience signal ---
    if hireability.total_score >= 75:
        risk -= 5
        modifiers.append("Strong overall hireability (-5)")
    elif hireability.total_score < 35:
        risk += 5
        modifiers.append("Weak overall hireability (+5)")

    # Clamp
    risk = max(5, min(95, risk))

    label = _label_from_score(risk)
    timeline = _timeline_adjust(profile.timeline_years, risk, profile.base_risk)

    # --- Personalized tips ---
    tips = _generate_tips(risk, role_key, skills_lower, resume, github)

    return RiskResult(
        risk_score=round(risk, 1),
        risk_label=label,
        timeline_years=timeline,
        role_profile=profile,
        modifiers_applied=modifiers,
        personalized_tips=tips,
        most_at_risk_tasks=profile.most_at_risk,
        resilient_tasks=profile.resilient_aspects,
    )


def _generate_tips(
    risk: float,
    role: str,
    skills: set[str],
    resume: ResumeData,
    github: GitHubData,
) -> list[str]:
    """Generate actionable tips to reduce AI displacement risk."""
    tips = []

    # Universal tips based on risk level
    if risk >= 50:
        tips.append(
            "Urgently upskill in AI/ML tools - learn to work *with* AI rather than compete against it"
        )
    if risk >= 35:
        tips.append(
            "Focus on skills AI struggles with: system design, stakeholder management, and ambiguous problem-solving"
        )

    # Role-specific
    if role == "data_scientist":
        if "causal inference" not in skills and "experiment design" not in skills:
            tips.append(
                "Learn causal inference and experiment design - these are much harder to automate than predictive modeling"
            )
        tips.append(
            "Move beyond dashboards: frame analyses as business decisions, not just charts"
        )
    elif role == "software_engineer":
        if "kubernetes" not in skills and "distributed systems" not in skills:
            tips.append(
                "Deepen infrastructure and distributed systems skills - AI generates code but can't architect systems"
            )
        tips.append(
            "Master AI-augmented development workflows (Copilot, Claude, Cursor) to multiply your output"
        )
    elif role == "ml_engineer":
        tips.append(
            "Specialize in production ML: monitoring, reliability, and cost optimization are resilient skills"
        )
    elif role == "ai_engineer":
        tips.append(
            "Stay at the frontier: fine-tuning, evaluation, and multi-agent systems are durable specializations"
        )

    # Skill gaps
    if not resume.ai_tools_mentioned:
        tips.append(
            "Start using AI coding assistants daily - employers increasingly expect AI-augmented productivity"
        )
    if not github.profile_found:
        tips.append(
            "Build a public GitHub portfolio showcasing projects that use modern AI tools"
        )

    # Experience-based
    if resume.experience_years < 2:
        tips.append(
            "Early-career professionals should focus on building unique expertise in a niche that AI can't easily replicate"
        )

    return tips[:6]  # Cap at 6 tips

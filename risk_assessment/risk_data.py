"""
AI Job Displacement Risk Data
Estimates how likely different job roles and skill profiles
are to be significantly impacted by AI automation.

Sources (conceptual):
- McKinsey Global Institute reports on automation
- World Economic Forum Future of Jobs reports
- Stanford HAI AI Index
- OpenAI/UPenn research on LLM labor market impact
"""

from dataclasses import dataclass


@dataclass
class RoleRiskProfile:
    """Risk profile for a specific job role."""
    base_risk: float          # 0-100 base automation risk
    timeline_years: int       # Estimated years before significant impact
    risk_label: str           # "Low", "Moderate", "High", "Very High"
    description: str          # Human-readable summary
    most_at_risk: list[str]   # Sub-tasks most likely automated
    resilient_aspects: list[str]  # Sub-tasks likely to remain human


ROLE_RISK_PROFILES = {
    "software_engineer": RoleRiskProfile(
        base_risk=38,
        timeline_years=8,
        risk_label="Moderate",
        description=(
            "AI coding assistants are rapidly improving at routine code generation, "
            "bug fixes, and boilerplate. However, system design, architecture decisions, "
            "and cross-team coordination remain deeply human. Engineers who adapt to "
            "AI-augmented workflows will likely see productivity gains rather than displacement."
        ),
        most_at_risk=[
            "Boilerplate and CRUD code generation",
            "Simple bug fixes and code reviews",
            "Writing unit tests for straightforward logic",
            "Documentation generation",
            "Dependency updates and migrations",
        ],
        resilient_aspects=[
            "System architecture and design trade-offs",
            "Cross-team technical leadership",
            "Debugging complex distributed systems",
            "Security and reliability engineering",
            "Product-engineering collaboration",
        ],
    ),
    "ml_engineer": RoleRiskProfile(
        base_risk=30,
        timeline_years=10,
        risk_label="Low-Moderate",
        description=(
            "ML Engineers build the infrastructure that powers AI itself. While AutoML "
            "and foundation models reduce the need for custom model training, the demand "
            "for deploying, monitoring, and scaling ML systems continues to grow. "
            "This role is more likely to evolve than disappear."
        ),
        most_at_risk=[
            "Hyperparameter tuning and basic model selection",
            "Standard data pipeline construction",
            "Routine model retraining and versioning",
            "Feature engineering for tabular data",
        ],
        resilient_aspects=[
            "ML system design and MLOps architecture",
            "Model reliability, monitoring, and incident response",
            "Custom model development for novel domains",
            "Optimizing inference at scale (cost, latency)",
            "Bridging research and production",
        ],
    ),
    "data_scientist": RoleRiskProfile(
        base_risk=52,
        timeline_years=5,
        risk_label="Moderate-High",
        description=(
            "LLMs and AI analytics tools are automating many traditional data science "
            "tasks: EDA, visualization, basic modeling, and report generation. "
            "Data scientists who focus purely on SQL + sklearn are most exposed. "
            "Those who move toward causal inference, experiment design, or domain-specific "
            "modeling retain strong positioning."
        ),
        most_at_risk=[
            "Exploratory data analysis and visualization",
            "Standard predictive modeling (classification/regression)",
            "Dashboard and report generation",
            "Basic SQL analytics and KPI tracking",
            "Data cleaning and preprocessing",
        ],
        resilient_aspects=[
            "Experiment design and causal inference",
            "Domain-specific statistical modeling",
            "Stakeholder communication and decision framing",
            "Novel research and methodology development",
            "Ethics, fairness, and bias auditing",
        ],
    ),
    "ai_engineer": RoleRiskProfile(
        base_risk=22,
        timeline_years=12,
        risk_label="Low",
        description=(
            "AI Engineers are building the very systems that automate other roles. "
            "Demand for this role is accelerating as every industry adopts AI. "
            "While low-code AI tools lower the barrier for simple use cases, "
            "production-grade AI systems still require deep expertise."
        ),
        most_at_risk=[
            "Prompt engineering for simple use cases",
            "Wrapper apps around foundation model APIs",
            "Basic RAG pipeline setup",
        ],
        resilient_aspects=[
            "Fine-tuning and training custom models",
            "AI safety, alignment, and evaluation",
            "Complex multi-agent system architecture",
            "Performance optimization and cost engineering",
            "Novel AI application design",
            "Regulatory compliance and responsible AI",
        ],
    ),
}


# Skill-based risk modifiers
# Positive values INCREASE risk, negative values DECREASE risk
SKILL_RISK_MODIFIERS = {
    # Skills that reduce risk (make you harder to replace)
    "kubernetes": -4,
    "system design": -5,
    "mlops": -5,
    "rust": -3,
    "go": -3,
    "security": -4,
    "distributed systems": -5,
    "langchain": -3,
    "llm": -4,
    "transformers": -4,
    "rag": -3,
    "fine-tuning": -5,
    "causal inference": -5,
    "experiment design": -5,
    "pytorch": -3,
    "tensorflow": -3,

    # Skills that are more automatable (increase risk if they're your *only* skills)
    "sql": 2,
    "excel": 4,
    "tableau": 3,
    "power bi": 3,
    "basic python": 2,
    "html": 3,
    "css": 3,
    "wordpress": 5,
    "manual testing": 6,
}

# Experience-based risk modifiers
EXPERIENCE_RISK_MODIFIERS = [
    # (min_years, max_years, modifier)
    (0, 1, 8),      # Entry level: higher risk
    (1, 3, 4),      # Junior: moderate extra risk
    (3, 5, 0),      # Mid: baseline
    (5, 8, -5),     # Senior: lower risk (leadership, judgment)
    (8, 12, -10),   # Staff: significantly lower (architecture, strategy)
    (12, 100, -12), # Principal+: lowest (irreplaceable judgment)
]

# AI readiness modifiers
AI_READINESS_MODIFIERS = {
    "uses_ai_tools": -6,       # Already augmented by AI
    "modern_ai_stack": -8,     # Builds AI systems
    "no_ai_awareness": 10,     # Not adapting
}

# GitHub activity modifiers
GITHUB_RISK_MODIFIERS = {
    "active_oss": -3,          # Active open source = adaptable
    "ai_repos": -5,            # Building AI projects
    "no_github": 3,            # No public code presence
}

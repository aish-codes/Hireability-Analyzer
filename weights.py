"""
Scoring Weights and Rubrics
Defines how different signals contribute to hireability score
"""

from dataclasses import dataclass
from typing import Dict


@dataclass
class CategoryWeights:
    """
    Weights for each scoring category
    All weights should sum to 1.0
    """
    technical_skills: float = 0.20
    experience: float = 0.20
    github_presence: float = 0.20
    kaggle_performance: float = 0.15
    ai_era_readiness: float = 0.10
    communication_quality: float = 0.10
    notable_achievements: float = 0.05


# Default weights
DEFAULT_WEIGHTS = CategoryWeights()

# Role-specific weight adjustments
ROLE_WEIGHTS = {
    "ml_engineer": CategoryWeights(
        technical_skills=0.20,
        experience=0.15,
        github_presence=0.20,
        kaggle_performance=0.20,  # Higher for ML
        ai_era_readiness=0.10,
        communication_quality=0.10,
        notable_achievements=0.05
    ),
    "data_scientist": CategoryWeights(
        technical_skills=0.18,
        experience=0.15,
        github_presence=0.15,
        kaggle_performance=0.25,  # Highest for DS
        ai_era_readiness=0.10,
        communication_quality=0.12,
        notable_achievements=0.05
    ),
    "software_engineer": CategoryWeights(
        technical_skills=0.22,
        experience=0.22,
        github_presence=0.25,  # Higher for SWE
        kaggle_performance=0.05,  # Lower for general SWE
        ai_era_readiness=0.10,
        communication_quality=0.11,
        notable_achievements=0.05
    ),
    "ai_engineer": CategoryWeights(
        technical_skills=0.20,
        experience=0.15,
        github_presence=0.18,
        kaggle_performance=0.15,
        ai_era_readiness=0.17,  # Highest for AI Engineer
        communication_quality=0.10,
        notable_achievements=0.05
    ),
}


# Scoring rubrics for each category
SKILL_TIERS = {
    # Tier 1 - Hot skills (15 points each, max 3)
    "tier1": {
        "pytorch", "tensorflow", "langchain", "llm", "transformers",
        "kubernetes", "rust", "go", "mlops"
    },
    # Tier 2 - Strong skills (10 points each, max 5)
    "tier2": {
        "python", "typescript", "react", "aws", "gcp", "azure",
        "docker", "spark", "kafka", "deep learning", "machine learning"
    },
    # Tier 3 - Solid skills (5 points each, max 10)
    "tier3": {
        "javascript", "java", "c++", "sql", "postgresql", "mongodb",
        "fastapi", "django", "node.js", "pandas", "numpy"
    }
}


# Experience scoring brackets
EXPERIENCE_BRACKETS = [
    (0, 1, 10),      # 0-1 years: 10 points (entry level)
    (1, 3, 30),      # 1-3 years: 30 points (junior)
    (3, 5, 50),      # 3-5 years: 50 points (mid)
    (5, 8, 70),      # 5-8 years: 70 points (senior)
    (8, 12, 85),     # 8-12 years: 85 points (staff)
    (12, 20, 95),    # 12-20 years: 95 points (principal)
    (20, 100, 100),  # 20+ years: 100 points (distinguished)
]


# GitHub scoring rubrics
GITHUB_SCORING = {
    "stars": {
        "thresholds": [(0, 0), (10, 10), (50, 25), (200, 50), (1000, 75), (5000, 100)],
    },
    "repos": {
        "thresholds": [(0, 0), (5, 20), (15, 40), (30, 60), (50, 80), (100, 100)],
    },
    "followers": {
        "thresholds": [(0, 0), (10, 10), (50, 30), (200, 50), (1000, 80), (5000, 100)],
    },
    "activity_bonus": {
        "daily": 20,
        "weekly": 15,
        "monthly": 10,
        "sporadic": 0
    }
}


# Kaggle scoring rubrics
KAGGLE_SCORING = {
    "tier": {
        "novice": 10,
        "contributor": 25,
        "expert": 50,
        "master": 80,
        "grandmaster": 100
    },
    "medals": {
        "gold": 15,
        "silver": 8,
        "bronze": 3
    },
    "competitions_bonus": {
        "thresholds": [(0, 0), (5, 10), (15, 25), (30, 40), (50, 50)]
    }
}


# AI-era readiness scoring
AI_READINESS_SCORING = {
    "tools_mentioned": {
        # Points per AI tool mentioned (max 30)
        "max_points": 30,
        "points_per_tool": 10
    },
    "modern_stack": {
        # Bonus for modern ML/AI skills
        "langchain": 15,
        "llm": 15,
        "transformers": 10,
        "rag": 15,
        "vector database": 10,
        "mlops": 10
    }
}


# Communication quality scoring
COMMUNICATION_SCORING = {
    "impact_statements": {
        # Points for quantified impact
        "max_points": 40,
        "points_per_statement": 8
    },
    "readme_quality": {
        # GitHub repos with descriptions
        "max_points": 30,
        "threshold_percentage": 0.7  # 70% of repos should have descriptions
    },
    "documentation_signals": {
        # Presence of documentation artifacts
        "max_points": 30
    }
}


# Notable achievements scoring
ACHIEVEMENT_SCORING = {
    "big_tech": 30,           # Worked at FAANG/Big Tech
    "high_stars": 25,         # >1000 stars on a project
    "kaggle_master": 25,      # Kaggle Master or Grandmaster
    "advanced_degree": 15,    # PhD or Masters
    "high_impact": 5,         # Per significant impact statement (max 25)
}


def get_weights_for_role(role: str) -> CategoryWeights:
    """Get appropriate weights for a given role"""
    role_key = role.lower().replace(" ", "_").replace("-", "_")
    return ROLE_WEIGHTS.get(role_key, DEFAULT_WEIGHTS)


def interpolate_score(value: float, thresholds: list) -> float:
    """
    Interpolate a score based on value and threshold list
    Thresholds should be list of (value, score) tuples
    """
    if not thresholds:
        return 0
    
    # Below minimum
    if value <= thresholds[0][0]:
        return thresholds[0][1]
    
    # Above maximum
    if value >= thresholds[-1][0]:
        return thresholds[-1][1]
    
    # Find bracket and interpolate
    for i in range(len(thresholds) - 1):
        low_val, low_score = thresholds[i]
        high_val, high_score = thresholds[i + 1]
        
        if low_val <= value < high_val:
            # Linear interpolation
            ratio = (value - low_val) / (high_val - low_val)
            return low_score + ratio * (high_score - low_score)
    
    return thresholds[-1][1]

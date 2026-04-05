"""
Hireability Scoring Engine
Combines all signals into a final hireability score
"""

import os
import sys

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dataclasses import dataclass, field
from typing import Optional

from analyzers import ResumeData, GitHubData, KaggleData, get_tier_score
from .weights import (
    CategoryWeights,
    get_weights_for_role,
    DEFAULT_WEIGHTS,
    SKILL_TIERS,
    EXPERIENCE_BRACKETS,
    GITHUB_SCORING,
    KAGGLE_SCORING,
    AI_READINESS_SCORING,
    COMMUNICATION_SCORING,
    ACHIEVEMENT_SCORING,
    interpolate_score,
)


@dataclass
class CategoryScore:
    """Score for a single category"""
    name: str
    score: float  # 0-100
    weight: float
    weighted_score: float
    details: dict = field(default_factory=dict)
    recommendations: list[str] = field(default_factory=list)


@dataclass
class HireabilityResult:
    """Complete hireability analysis result"""
    # Overall scores
    total_score: float  # 0-100
    confidence: float  # How confident we are in the score
    
    # Category breakdowns
    categories: list[CategoryScore] = field(default_factory=list)
    
    # Summary
    strengths: list[str] = field(default_factory=list)
    areas_for_improvement: list[str] = field(default_factory=list)
    
    # Tier classification
    tier: str = ""  # "Entry", "Junior", "Mid", "Senior", "Staff", "Principal"
    
    # Raw data references
    resume_data: Optional[ResumeData] = None
    github_data: Optional[GitHubData] = None
    kaggle_data: Optional[KaggleData] = None


class HireabilityScorer:
    """Main scoring engine for hireability analysis"""
    
    def __init__(self, role: str = "general"):
        self.role = role
        self.weights = get_weights_for_role(role)
    
    def score_technical_skills(self, resume: ResumeData) -> CategoryScore:
        """Score technical skills from resume"""
        score = 0
        details = {"tier1": [], "tier2": [], "tier3": [], "other": []}
        recommendations = []
        
        skills_lower = [s.lower() for s in resume.skills]
        
        # Score tier 1 skills (max 45 points)
        tier1_found = [s for s in skills_lower if s in SKILL_TIERS["tier1"]]
        tier1_score = min(len(tier1_found) * 15, 45)
        details["tier1"] = tier1_found
        score += tier1_score
        
        # Score tier 2 skills (max 35 points)
        tier2_found = [s for s in skills_lower if s in SKILL_TIERS["tier2"]]
        tier2_score = min(len(tier2_found) * 7, 35)
        details["tier2"] = tier2_found
        score += tier2_score
        
        # Score tier 3 skills (max 20 points)
        tier3_found = [s for s in skills_lower if s in SKILL_TIERS["tier3"]]
        tier3_score = min(len(tier3_found) * 4, 20)
        details["tier3"] = tier3_found
        score += tier3_score
        
        # Cap at 100
        score = min(score, 100)
        
        # Generate recommendations
        if not tier1_found:
            recommendations.append(
                "Consider learning high-demand skills like PyTorch, LangChain, or Kubernetes"
            )
        if len(skills_lower) < 5:
            recommendations.append(
                "Your resume could benefit from listing more technical skills"
            )
        
        return CategoryScore(
            name="Technical Skills",
            score=score,
            weight=self.weights.technical_skills,
            weighted_score=score * self.weights.technical_skills,
            details=details,
            recommendations=recommendations
        )
    
    def score_experience(self, resume: ResumeData) -> CategoryScore:
        """Score experience level"""
        years = resume.experience_years
        score = 0
        details = {
            "years": years,
            "companies": resume.companies,
            "level": ""
        }
        recommendations = []
        
        # Base score from years
        for min_years, max_years, points in EXPERIENCE_BRACKETS:
            if min_years <= years < max_years:
                score = points
                break
        
        # Bonus for notable companies (max 15 points)
        company_bonus = min(len(resume.companies) * 5, 15)
        score = min(score + company_bonus, 100)
        
        # Determine level
        if years < 1:
            details["level"] = "Entry Level"
        elif years < 3:
            details["level"] = "Junior"
        elif years < 5:
            details["level"] = "Mid-Level"
        elif years < 8:
            details["level"] = "Senior"
        elif years < 12:
            details["level"] = "Staff"
        else:
            details["level"] = "Principal/Distinguished"
        
        # Recommendations
        if years < 2 and not resume.companies:
            recommendations.append(
                "Consider internships or contributions to open source to build experience"
            )
        
        return CategoryScore(
            name="Experience",
            score=score,
            weight=self.weights.experience,
            weighted_score=score * self.weights.experience,
            details=details,
            recommendations=recommendations
        )
    
    def score_github(self, github: GitHubData) -> CategoryScore:
        """Score GitHub presence and activity"""
        if not github.profile_found:
            return CategoryScore(
                name="GitHub Presence",
                score=0,
                weight=self.weights.github_presence,
                weighted_score=0,
                details={"error": github.error or "Profile not found"},
                recommendations=["Create a GitHub profile to showcase your work"]
            )
        
        details = {
            "repos": github.public_repos,
            "stars": github.total_stars,
            "followers": github.followers,
            "languages": list(github.languages.keys())[:5],
            "activity": github.commit_frequency
        }
        recommendations = []
        
        # Stars score (30%)
        stars_score = interpolate_score(
            github.total_stars,
            GITHUB_SCORING["stars"]["thresholds"]
        )
        
        # Repos score (25%)
        repos_score = interpolate_score(
            github.original_repos,
            GITHUB_SCORING["repos"]["thresholds"]
        )
        
        # Followers score (20%)
        followers_score = interpolate_score(
            github.followers,
            GITHUB_SCORING["followers"]["thresholds"]
        )
        
        # Activity bonus (25%)
        activity_bonus = GITHUB_SCORING["activity_bonus"].get(
            github.commit_frequency, 0
        )
        
        # Weighted combination
        score = (
            stars_score * 0.30 +
            repos_score * 0.25 +
            followers_score * 0.20 +
            activity_bonus * 1.25  # Scale up since max is 20
        )
        
        # Recent activity bonus
        if github.recent_activity:
            score = min(score + 5, 100)
        
        score = min(score, 100)
        
        # Recommendations
        if github.total_stars < 10:
            recommendations.append(
                "Build projects that others would want to star - solve real problems"
            )
        if github.commit_frequency in ["sporadic", "monthly"]:
            recommendations.append(
                "More consistent GitHub activity would strengthen your profile"
            )
        if github.has_readme_repos < github.original_repos * 0.5:
            recommendations.append(
                "Add README files and descriptions to your repositories"
            )
        
        return CategoryScore(
            name="GitHub Presence",
            score=score,
            weight=self.weights.github_presence,
            weighted_score=score * self.weights.github_presence,
            details=details,
            recommendations=recommendations
        )
    
    def score_kaggle(self, kaggle: KaggleData) -> CategoryScore:
        """Score Kaggle performance"""
        if not kaggle.profile_found:
            return CategoryScore(
                name="Kaggle Performance",
                score=0,
                weight=self.weights.kaggle_performance,
                weighted_score=0,
                details={"error": kaggle.error or "Profile not found"},
                recommendations=[
                    "Create a Kaggle profile and participate in competitions "
                    "to demonstrate ML/DS skills"
                ]
            )
        
        details = {
            "tier": kaggle.tier,
            "medals": {
                "gold": kaggle.total_gold,
                "silver": kaggle.total_silver,
                "bronze": kaggle.total_bronze
            },
            "competitions": kaggle.competitions_entered,
            "notebooks": kaggle.notebooks_count
        }
        recommendations = []
        
        # Tier score (50%)
        tier_score = KAGGLE_SCORING["tier"].get(kaggle.tier.lower(), 10)
        
        # Medals score (35%)
        medal_score = (
            kaggle.total_gold * KAGGLE_SCORING["medals"]["gold"] +
            kaggle.total_silver * KAGGLE_SCORING["medals"]["silver"] +
            kaggle.total_bronze * KAGGLE_SCORING["medals"]["bronze"]
        )
        medal_score = min(medal_score, 100)
        
        # Competitions bonus (15%)
        comp_thresholds = KAGGLE_SCORING["competitions_bonus"]["thresholds"]
        comp_bonus = interpolate_score(kaggle.competitions_entered, comp_thresholds)
        
        # Weighted combination
        score = (
            tier_score * 0.50 +
            medal_score * 0.35 +
            comp_bonus * 0.15
        )
        
        score = min(score, 100)
        
        # Recommendations
        if kaggle.tier.lower() in ["novice", "contributor"]:
            recommendations.append(
                "Participate in more Kaggle competitions to improve your tier"
            )
        if kaggle.notebooks_count < 5:
            recommendations.append(
                "Publish Kaggle notebooks showcasing your analysis techniques"
            )
        
        return CategoryScore(
            name="Kaggle Performance",
            score=score,
            weight=self.weights.kaggle_performance,
            weighted_score=score * self.weights.kaggle_performance,
            details=details,
            recommendations=recommendations
        )
    
    def score_ai_readiness(self, resume: ResumeData, github: GitHubData) -> CategoryScore:
        """Score AI-era readiness"""
        details = {
            "ai_tools": resume.ai_tools_mentioned,
            "modern_skills": []
        }
        recommendations = []
        
        # AI tools mentioned (40%)
        tools_score = min(
            len(resume.ai_tools_mentioned) * AI_READINESS_SCORING["tools_mentioned"]["points_per_tool"],
            AI_READINESS_SCORING["tools_mentioned"]["max_points"]
        )
        
        # Modern stack skills (60%)
        modern_score = 0
        skills_lower = [s.lower() for s in resume.skills]
        
        for skill, points in AI_READINESS_SCORING["modern_stack"].items():
            if skill in skills_lower:
                modern_score += points
                details["modern_skills"].append(skill)
        
        modern_score = min(modern_score, 60)
        
        # Combine
        score = tools_score + modern_score
        
        # Bonus for recent GitHub activity with AI-related repos
        if github.profile_found:
            ai_languages = {"python", "jupyter notebook"}
            if any(lang.lower() in ai_languages for lang in github.languages.keys()):
                score = min(score + 10, 100)
        
        # Recommendations
        if not resume.ai_tools_mentioned:
            recommendations.append(
                "Mention your experience with AI coding assistants (Copilot, Claude, etc.)"
            )
        if not details["modern_skills"]:
            recommendations.append(
                "Learn modern AI/ML stack: LangChain, RAG, vector databases"
            )
        
        return CategoryScore(
            name="AI-Era Readiness",
            score=score,
            weight=self.weights.ai_era_readiness,
            weighted_score=score * self.weights.ai_era_readiness,
            details=details,
            recommendations=recommendations
        )
    
    def score_communication(self, resume: ResumeData, github: GitHubData) -> CategoryScore:
        """Score communication quality signals"""
        details = {
            "impact_statements": len(resume.impact_statements),
            "quantified_results": resume.has_quantified_impact,
            "readme_coverage": 0
        }
        recommendations = []
        
        # Impact statements (40%)
        impact_score = min(
            len(resume.impact_statements) * COMMUNICATION_SCORING["impact_statements"]["points_per_statement"],
            COMMUNICATION_SCORING["impact_statements"]["max_points"]
        )
        
        # README/documentation quality (30%)
        readme_score = 0
        if github.profile_found and github.original_repos > 0:
            readme_ratio = github.has_readme_repos / github.original_repos
            details["readme_coverage"] = readme_ratio
            if readme_ratio >= COMMUNICATION_SCORING["readme_quality"]["threshold_percentage"]:
                readme_score = COMMUNICATION_SCORING["readme_quality"]["max_points"]
            else:
                readme_score = readme_ratio * COMMUNICATION_SCORING["readme_quality"]["max_points"]
        
        # Project documentation (30%) - estimate from project count and descriptions
        doc_score = min(resume.project_count * 5, COMMUNICATION_SCORING["documentation_signals"]["max_points"])
        
        score = impact_score + readme_score + doc_score
        score = min(score, 100)
        
        # Recommendations
        if not resume.has_quantified_impact:
            recommendations.append(
                "Add quantified impact to your resume (e.g., 'Reduced latency by 40%')"
            )
        if github.profile_found and details["readme_coverage"] < 0.5:
            recommendations.append(
                "Write detailed README files for your GitHub projects"
            )
        
        return CategoryScore(
            name="Communication Quality",
            score=score,
            weight=self.weights.communication_quality,
            weighted_score=score * self.weights.communication_quality,
            details=details,
            recommendations=recommendations
        )
    
    def score_achievements(
        self, 
        resume: ResumeData, 
        github: GitHubData, 
        kaggle: KaggleData
    ) -> CategoryScore:
        """Score notable achievements"""
        details = {"achievements": []}
        recommendations = []
        score = 0
        
        # Big tech experience
        if resume.companies:
            score += ACHIEVEMENT_SCORING["big_tech"]
            details["achievements"].append(f"Worked at: {', '.join(resume.companies)}")
        
        # High GitHub stars
        if github.profile_found and github.total_stars >= 1000:
            score += ACHIEVEMENT_SCORING["high_stars"]
            details["achievements"].append(f"Popular open source ({github.total_stars} stars)")
        
        # Kaggle Master+
        if kaggle.profile_found and kaggle.tier.lower() in ["master", "grandmaster"]:
            score += ACHIEVEMENT_SCORING["kaggle_master"]
            details["achievements"].append(f"Kaggle {kaggle.tier.title()}")
        
        # Advanced degree
        if resume.education:
            for edu in resume.education:
                if edu.get("degree") in ["PhD", "Masters", "MBA"]:
                    score += ACHIEVEMENT_SCORING["advanced_degree"]
                    details["achievements"].append(f"{edu['degree']} degree")
                    break
        
        # Impact statements
        impact_bonus = min(
            len(resume.impact_statements) * ACHIEVEMENT_SCORING["high_impact"],
            25
        )
        score += impact_bonus
        
        score = min(score, 100)
        
        if not details["achievements"]:
            recommendations.append(
                "Build standout achievements: popular open source, competition wins, or notable company experience"
            )
        
        return CategoryScore(
            name="Notable Achievements",
            score=score,
            weight=self.weights.notable_achievements,
            weighted_score=score * self.weights.notable_achievements,
            details=details,
            recommendations=recommendations
        )
    
    def calculate_confidence(
        self,
        resume: ResumeData,
        github: GitHubData,
        kaggle: KaggleData
    ) -> float:
        """
        Calculate confidence in the score based on data completeness
        Returns value between 0.5 and 1.0
        """
        confidence = 0.5  # Base confidence
        
        # Resume data quality
        if resume.skills:
            confidence += 0.1
        if resume.experience_years > 0:
            confidence += 0.1
        
        # GitHub data availability
        if github.profile_found:
            confidence += 0.15
        
        # Kaggle data availability
        if kaggle.profile_found:
            confidence += 0.1
        
        # Bonus for rich data
        if resume.has_quantified_impact:
            confidence += 0.05
        
        return min(confidence, 1.0)
    
    def determine_tier(self, score: float, experience_years: float) -> str:
        """Determine career tier based on score and experience"""
        if experience_years < 1:
            return "Entry Level"
        elif experience_years < 3:
            if score >= 70:
                return "Strong Junior"
            return "Junior"
        elif experience_years < 5:
            if score >= 75:
                return "Strong Mid-Level"
            return "Mid-Level"
        elif experience_years < 8:
            if score >= 80:
                return "Strong Senior"
            return "Senior"
        elif experience_years < 12:
            if score >= 85:
                return "Strong Staff"
            return "Staff"
        else:
            if score >= 90:
                return "Distinguished"
            return "Principal"
    
    def generate_strengths_and_improvements(
        self, 
        categories: list[CategoryScore]
    ) -> tuple[list[str], list[str]]:
        """Generate summary of strengths and areas for improvement"""
        strengths = []
        improvements = []
        
        # Sort categories by score
        sorted_cats = sorted(categories, key=lambda x: x.score, reverse=True)
        
        # Top 3 are strengths
        for cat in sorted_cats[:3]:
            if cat.score >= 60:
                strengths.append(f"{cat.name}: {cat.score:.0f}/100")
        
        # Bottom categories with recommendations
        for cat in sorted_cats:
            if cat.score < 50 and cat.recommendations:
                improvements.extend(cat.recommendations[:1])
        
        # Limit to top recommendations
        improvements = improvements[:5]
        
        return strengths, improvements
    
    def calculate(
        self,
        resume: Optional[ResumeData] = None,
        github: Optional[GitHubData] = None,
        kaggle: Optional[KaggleData] = None
    ) -> HireabilityResult:
        """
        Main scoring function - calculates complete hireability result
        """
        # Use empty data if not provided
        if resume is None:
            resume = ResumeData()
        if github is None:
            github = GitHubData(profile_found=False)
        if kaggle is None:
            kaggle = KaggleData(profile_found=False)
        
        # Calculate all category scores
        categories = [
            self.score_technical_skills(resume),
            self.score_experience(resume),
            self.score_github(github),
            self.score_kaggle(kaggle),
            self.score_ai_readiness(resume, github),
            self.score_communication(resume, github),
            self.score_achievements(resume, github, kaggle),
        ]
        
        # Calculate total weighted score
        total_score = sum(cat.weighted_score for cat in categories)
        
        # Calculate confidence
        confidence = self.calculate_confidence(resume, github, kaggle)
        
        # Determine tier
        tier = self.determine_tier(total_score, resume.experience_years)
        
        # Generate summary
        strengths, improvements = self.generate_strengths_and_improvements(categories)
        
        return HireabilityResult(
            total_score=round(total_score, 1),
            confidence=round(confidence, 2),
            categories=categories,
            strengths=strengths,
            areas_for_improvement=improvements,
            tier=tier,
            resume_data=resume,
            github_data=github,
            kaggle_data=kaggle
        )


def calculate_hireability(
    resume: Optional[ResumeData] = None,
    github: Optional[GitHubData] = None,
    kaggle: Optional[KaggleData] = None,
    role: str = "general"
) -> HireabilityResult:
    """Convenience function for calculating hireability"""
    scorer = HireabilityScorer(role=role)
    return scorer.calculate(resume, github, kaggle)

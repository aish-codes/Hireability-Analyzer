"""
GitHub Profile Analyzer Module
Fetches and analyzes GitHub profile data for hireability signals
"""

import os
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Optional
import httpx


@dataclass
class GitHubData:
    """Structured GitHub profile data"""
    username: str = ""
    
    # Basic stats
    public_repos: int = 0
    followers: int = 0
    following: int = 0
    account_age_years: float = 0.0
    
    # Repository analysis
    total_stars: int = 0
    total_forks: int = 0
    languages: dict = field(default_factory=dict)  # language -> bytes
    top_repos: list[dict] = field(default_factory=list)
    
    # Activity signals
    contributions_last_year: int = 0
    commit_frequency: str = ""  # "daily", "weekly", "monthly", "sporadic"
    recent_activity: bool = False  # Active in last 30 days
    
    # Quality signals
    has_readme_repos: int = 0
    avg_repo_size: int = 0
    original_repos: int = 0  # Non-forked repos
    
    # Collaboration signals
    pr_count: int = 0
    issues_count: int = 0
    
    # Error handling
    error: Optional[str] = None
    profile_found: bool = True


class GitHubAnalyzer:
    """Analyzes GitHub profiles for hireability signals"""
    
    BASE_URL = "https://api.github.com"
    
    def __init__(self, token: Optional[str] = None):
        """Initialize with optional GitHub token for higher rate limits"""
        self.token = token or os.getenv("GITHUB_TOKEN")
        self.headers = {
            "Accept": "application/vnd.github.v3+json",
            "User-Agent": "Hireability-Analyzer"
        }
        if self.token:
            self.headers["Authorization"] = f"token {self.token}"
    
    def _make_request(self, endpoint: str) -> dict | list | None:
        """Make authenticated request to GitHub API"""
        try:
            with httpx.Client(timeout=30.0) as client:
                response = client.get(
                    f"{self.BASE_URL}{endpoint}",
                    headers=self.headers
                )
                
                if response.status_code == 404:
                    return None
                elif response.status_code == 403:
                    # Rate limited
                    return {"error": "rate_limited"}
                
                response.raise_for_status()
                return response.json()
        except Exception as e:
            return {"error": str(e)}
    
    def get_user_profile(self, username: str) -> dict | None:
        """Fetch basic user profile"""
        return self._make_request(f"/users/{username}")
    
    def get_user_repos(self, username: str, per_page: int = 100) -> list:
        """Fetch user's repositories"""
        repos = []
        page = 1
        
        while True:
            result = self._make_request(
                f"/users/{username}/repos?per_page={per_page}&page={page}&sort=updated"
            )
            
            if not result or isinstance(result, dict) and "error" in result:
                break
            
            if not result:
                break
                
            repos.extend(result)
            
            if len(result) < per_page:
                break
            
            page += 1
            
            # Safety limit
            if page > 5:
                break
        
        return repos
    
    def get_contribution_stats(self, username: str) -> dict:
        """
        Get contribution statistics
        Note: GitHub's contribution graph requires authentication
        This is a simplified version using events
        """
        events = self._make_request(f"/users/{username}/events?per_page=100")
        
        if not events or isinstance(events, dict):
            return {"total": 0, "recent": False}
        
        # Count push events as proxy for commits
        push_events = [e for e in events if e.get("type") == "PushEvent"]
        
        # Check for recent activity
        recent = False
        if events:
            try:
                latest = datetime.fromisoformat(
                    events[0].get("created_at", "").replace("Z", "+00:00")
                )
                recent = (datetime.now(latest.tzinfo) - latest).days < 30
            except:
                pass
        
        return {
            "total": len(push_events) * 3,  # Rough estimate (events are limited)
            "recent": recent,
            "event_count": len(events)
        }
    
    def analyze_languages(self, repos: list) -> dict:
        """Aggregate language statistics across repos"""
        languages = {}
        
        for repo in repos:
            lang = repo.get("language")
            if lang:
                languages[lang] = languages.get(lang, 0) + repo.get("size", 0)
        
        # Sort by usage
        return dict(sorted(languages.items(), key=lambda x: x[1], reverse=True))
    
    def analyze_repo_quality(self, repos: list) -> dict:
        """Analyze repository quality signals"""
        if not repos:
            return {
                "has_readme": 0,
                "original": 0,
                "avg_size": 0,
                "with_description": 0
            }
        
        original = [r for r in repos if not r.get("fork", False)]
        with_description = [r for r in repos if r.get("description")]
        
        total_size = sum(r.get("size", 0) for r in original)
        
        return {
            "has_readme": len([r for r in repos if r.get("has_wiki") or r.get("description")]),
            "original": len(original),
            "avg_size": total_size // len(original) if original else 0,
            "with_description": len(with_description)
        }
    
    def get_top_repos(self, repos: list, limit: int = 5) -> list[dict]:
        """Get top repositories by stars"""
        # Filter out forks and sort by stars
        original_repos = [r for r in repos if not r.get("fork", False)]
        sorted_repos = sorted(
            original_repos,
            key=lambda x: x.get("stargazers_count", 0),
            reverse=True
        )
        
        return [
            {
                "name": r.get("name"),
                "description": (r.get("description") or "")[:100],
                "stars": r.get("stargazers_count", 0),
                "forks": r.get("forks_count", 0),
                "language": r.get("language"),
                "url": r.get("html_url")
            }
            for r in sorted_repos[:limit]
        ]
    
    def analyze(self, username: str) -> GitHubData:
        """Main analysis function - aggregates all GitHub signals"""
        
        # Fetch profile
        profile = self.get_user_profile(username)
        
        if not profile:
            return GitHubData(
                username=username,
                profile_found=False,
                error="Profile not found"
            )
        
        if isinstance(profile, dict) and "error" in profile:
            return GitHubData(
                username=username,
                profile_found=False,
                error=profile["error"]
            )
        
        # Fetch repos
        repos = self.get_user_repos(username)
        
        # Fetch contribution stats
        contrib_stats = self.get_contribution_stats(username)
        
        # Analyze languages
        languages = self.analyze_languages(repos)
        
        # Analyze repo quality
        quality = self.analyze_repo_quality(repos)
        
        # Calculate account age
        created_at = profile.get("created_at", "")
        account_age = 0.0
        if created_at:
            try:
                created = datetime.fromisoformat(created_at.replace("Z", "+00:00"))
                account_age = (datetime.now(created.tzinfo) - created).days / 365
            except:
                pass
        
        # Calculate totals
        total_stars = sum(r.get("stargazers_count", 0) for r in repos)
        total_forks = sum(r.get("forks_count", 0) for r in repos)
        
        # Determine commit frequency
        event_count = contrib_stats.get("event_count", 0)
        if event_count > 80:
            frequency = "daily"
        elif event_count > 40:
            frequency = "weekly"
        elif event_count > 10:
            frequency = "monthly"
        else:
            frequency = "sporadic"
        
        return GitHubData(
            username=username,
            public_repos=profile.get("public_repos", 0),
            followers=profile.get("followers", 0),
            following=profile.get("following", 0),
            account_age_years=round(account_age, 1),
            total_stars=total_stars,
            total_forks=total_forks,
            languages=languages,
            top_repos=self.get_top_repos(repos),
            contributions_last_year=contrib_stats.get("total", 0),
            commit_frequency=frequency,
            recent_activity=contrib_stats.get("recent", False),
            has_readme_repos=quality["with_description"],
            avg_repo_size=quality["avg_size"],
            original_repos=quality["original"],
            pr_count=0,  # Would need additional API calls
            issues_count=0,
            profile_found=True
        )


def analyze_github(username: str, token: Optional[str] = None) -> GitHubData:
    """Convenience function to analyze a GitHub profile"""
    analyzer = GitHubAnalyzer(token=token)
    return analyzer.analyze(username)

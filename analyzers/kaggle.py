"""
Kaggle Profile Analyzer Module
Fetches and analyzes Kaggle profile data for hireability signals
Uses Playwright headless browser to scrape the SPA-rendered profile page
"""

import re
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class KaggleData:
    """Structured Kaggle profile data"""
    username: str = ""

    # Tier and ranking
    tier: str = ""  # Novice, Contributor, Expert, Master, Grandmaster
    tier_category: str = ""  # Competitions, Notebooks, Datasets, Discussion
    ranking: int = 0
    ranking_total: int = 0
    highest_ranking: int = 0

    # Competition performance
    competitions_entered: int = 0
    competition_medals: dict = field(default_factory=dict)  # gold, silver, bronze
    competition_results: list[dict] = field(default_factory=list)
    best_competition_rank: int = 0

    # Notebooks/Kernels
    notebooks_count: int = 0
    notebook_votes: int = 0
    notebook_medals: dict = field(default_factory=dict)

    # Datasets
    datasets_count: int = 0
    dataset_votes: int = 0
    dataset_medals: dict = field(default_factory=dict)

    # Discussion
    discussion_count: int = 0
    discussion_medals: dict = field(default_factory=dict)

    # Overall medals
    total_gold: int = 0
    total_silver: int = 0
    total_bronze: int = 0
    total_medals: int = 0

    # Engagement signals
    followers: int = 0
    following: int = 0

    # Error handling
    error: Optional[str] = None
    profile_found: bool = True


# Kaggle tier hierarchy for scoring
KAGGLE_TIERS = {
    "novice": 1,
    "contributor": 2,
    "expert": 3,
    "master": 4,
    "grandmaster": 5
}


class KaggleAnalyzer:
    """
    Analyzes Kaggle profiles for hireability signals

    Uses Playwright headless browser to render the Kaggle SPA
    and extract profile data from the rendered DOM.
    """

    BASE_URL = "https://www.kaggle.com"

    def __init__(self, **kwargs):
        pass

    def _scrape_profile(self, username: str) -> dict:
        """
        Scrape profile page using Playwright headless browser.
        Returns parsed profile data dict or raises on failure.
        """
        from playwright.sync_api import sync_playwright

        data = {}

        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True, args=["--no-sandbox", "--disable-dev-shm-usage"])
            try:
                page = browser.new_page()
                response = page.goto(
                    f"{self.BASE_URL}/{username}",
                    wait_until="networkidle",
                    timeout=30000,
                )

                if response and response.status == 404:
                    return {"error": "Profile not found", "profile_found": False}

                page.wait_for_timeout(3000)

                body_text = page.query_selector("body").inner_text()

                # Check for valid profile
                if "Page Not Found" in body_text or "404" in body_text[:200]:
                    return {"error": "Profile not found", "profile_found": False}

                # --- Tab counts ---
                tab_map = {}
                tabs = re.findall(
                    r"(Competitions|Code|Discussion|Followers|Following)\s*\((\d+)\)",
                    body_text,
                )
                for name, count in tabs:
                    if name not in tab_map:
                        tab_map[name] = int(count)

                data["competitions_entered"] = tab_map.get("Competitions", 0)
                data["notebooks_count"] = tab_map.get("Code", 0)
                data["discussion_count"] = tab_map.get("Discussion", 0)
                data["followers"] = tab_map.get("Followers", 0)
                data["following"] = tab_map.get("Following", 0)

                # --- Tier ---
                tier_match = re.search(
                    r"(Competitions?|Notebooks?|Datasets?|Discussion)\s+"
                    r"(Novice|Contributor|Expert|Master|Grandmaster)",
                    body_text,
                    re.IGNORECASE,
                )
                if tier_match:
                    data["tier_category"] = tier_match.group(1)
                    data["tier"] = tier_match.group(2).lower()
                else:
                    data["tier"] = "novice"
                    data["tier_category"] = ""

                # --- Rank ---
                rank_match = re.search(r"([\d,]+)\s+of\s+([\d,]+)", body_text)
                if rank_match:
                    data["ranking"] = int(rank_match.group(1).replace(",", ""))
                    data["ranking_total"] = int(rank_match.group(2).replace(",", ""))

                highest_match = re.search(r"([\d,]+)\s*highest ever", body_text)
                if highest_match:
                    data["highest_ranking"] = int(
                        highest_match.group(1).replace(",", "")
                    )

                # --- Total medals ---
                medal_match = re.search(r"MEDALS\s*\n?\s*(\d+)", body_text)
                if medal_match:
                    data["total_medals"] = int(medal_match.group(1))

                # --- Competition results ---
                try:
                    comp_tab = page.query_selector(
                        f"text=Competitions ({data['competitions_entered']})"
                    )
                    if comp_tab:
                        comp_tab.click()
                        page.wait_for_timeout(3000)
                        comp_text = page.query_selector("body").inner_text()

                        results = re.findall(
                            r"emoji_events\s*\n(.+?)\n(.+?)\n(.+?)\n\n(\d+)/(\d+)",
                            comp_text,
                        )
                        competition_results = []
                        for name, series, meta, rank, total in results:
                            competition_results.append(
                                {
                                    "name": name.strip(),
                                    "series": series.strip(),
                                    "rank": int(rank),
                                    "total_teams": int(total),
                                    "percentile": round(
                                        int(rank) / int(total) * 100, 1
                                    ),
                                }
                            )
                        data["competition_results"] = competition_results

                        if competition_results:
                            data["best_competition_rank"] = min(
                                r["rank"] for r in competition_results
                            )
                except Exception:
                    pass

            finally:
                browser.close()

        data["profile_found"] = True
        return data

    def analyze(self, username: str) -> KaggleData:
        """Main analysis function - scrapes Kaggle profile via headless browser"""

        try:
            data = self._scrape_profile(username)
        except Exception as e:
            return KaggleData(
                username=username,
                profile_found=False,
                error=f"Failed to scrape profile: {e}",
            )

        if not data.get("profile_found", False):
            return KaggleData(
                username=username,
                profile_found=False,
                error=data.get("error", "Profile not found"),
            )

        total_medals = data.get("total_medals", 0)

        return KaggleData(
            username=username,
            tier=data.get("tier", "novice"),
            tier_category=data.get("tier_category", ""),
            ranking=data.get("ranking", 0),
            ranking_total=data.get("ranking_total", 0),
            highest_ranking=data.get("highest_ranking", 0),
            competitions_entered=data.get("competitions_entered", 0),
            competition_results=data.get("competition_results", []),
            best_competition_rank=data.get("best_competition_rank", 0),
            notebooks_count=data.get("notebooks_count", 0),
            discussion_count=data.get("discussion_count", 0),
            total_medals=total_medals,
            # Medal breakdown not available from page without detailed scraping;
            # conservatively assign all to bronze unless tier suggests otherwise
            total_bronze=total_medals,
            followers=data.get("followers", 0),
            following=data.get("following", 0),
            profile_found=True,
        )


def analyze_kaggle(username: str, **kwargs) -> KaggleData:
    """Convenience function to analyze a Kaggle profile"""
    analyzer = KaggleAnalyzer()
    return analyzer.analyze(username)


def get_tier_score(tier: str) -> int:
    """Convert tier to numeric score"""
    return KAGGLE_TIERS.get(tier.lower(), 1)

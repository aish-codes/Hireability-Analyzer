"""
Salary Estimator Module
Estimates salary based on hireability score and regional data
"""

import os
import sys

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dataclasses import dataclass
from typing import Optional

from scoring.engine import HireabilityResult
from .regional_data import (
    SALARY_DATA,
    CURRENCY_SYMBOLS,
    REGION_NAMES,
    TIER_TO_LEVEL,
    SalaryBand,
    get_salary_band,
    get_available_regions,
    get_available_roles,
)


@dataclass
class SalaryEstimate:
    """Salary estimation result"""
    # Range estimates
    low: int
    mid: int
    high: int
    
    # Metadata
    currency: str
    currency_symbol: str
    region: str
    region_display: str
    role: str
    level: str
    
    # Percentile explanation
    percentile_low: int  # e.g., 25
    percentile_high: int  # e.g., 75
    
    # Confidence
    confidence: float
    
    # Formatted strings for display
    formatted_range: str = ""
    formatted_mid: str = ""
    
    def __post_init__(self):
        """Generate formatted strings"""
        self.formatted_range = f"{self.currency_symbol}{self.low:,} - {self.currency_symbol}{self.high:,}"
        self.formatted_mid = f"{self.currency_symbol}{self.mid:,}"


class SalaryEstimator:
    """Estimates salary based on hireability analysis"""
    
    def __init__(self, region: str = "us", role: str = "software_engineer"):
        self.region = region.lower().replace(" ", "_")
        self.role = role.lower().replace(" ", "_").replace("-", "_")
    
    def _normalize_level(self, tier: str) -> str:
        """Convert tier string to salary level key"""
        tier_lower = tier.lower()
        return TIER_TO_LEVEL.get(tier_lower, "mid")
    
    def _adjust_for_score(
        self,
        band: SalaryBand,
        score: float,
        confidence: float
    ) -> tuple[int, int, int]:
        """
        Adjust salary band based on hireability score
        
        Score affects where in the band someone falls:
        - Score < 40: p25
        - Score 40-60: p25-p50
        - Score 60-80: p50-p75
        - Score > 80: p75-p90
        """
        if score < 40:
            low = band.p25
            mid = band.p25
            high = int(band.p25 + (band.p50 - band.p25) * 0.3)
        elif score < 60:
            ratio = (score - 40) / 20  # 0 to 1
            low = band.p25
            mid = int(band.p25 + (band.p50 - band.p25) * ratio)
            high = band.p50
        elif score < 80:
            ratio = (score - 60) / 20  # 0 to 1
            low = int(band.p25 + (band.p50 - band.p25) * 0.5)
            mid = int(band.p50 + (band.p75 - band.p50) * ratio)
            high = band.p75
        else:
            ratio = min((score - 80) / 20, 1)  # 0 to 1
            low = band.p50
            mid = int(band.p75 + (band.p90 - band.p75) * ratio)
            high = band.p90
        
        # Adjust range based on confidence
        # Lower confidence = wider range
        if confidence < 0.7:
            range_expansion = (1 - confidence) * 0.2
            adjustment = int((high - low) * range_expansion)
            low = max(low - adjustment, band.p25)
            high = min(high + adjustment, band.p90)
        
        return low, mid, high
    
    def estimate(
        self,
        hireability: HireabilityResult,
        region: Optional[str] = None,
        role: Optional[str] = None
    ) -> SalaryEstimate | None:
        """
        Estimate salary based on hireability result
        
        Args:
            hireability: The hireability analysis result
            region: Override region (optional)
            role: Override role (optional)
        
        Returns:
            SalaryEstimate or None if data not available
        """
        region = region or self.region
        role = role or self.role
        
        # Normalize inputs
        region = region.lower().replace(" ", "_")
        role = role.lower().replace(" ", "_").replace("-", "_")
        
        # Get the level from hireability tier
        level = self._normalize_level(hireability.tier)
        
        # Get base salary band
        band = get_salary_band(region, role, level)
        
        if not band:
            return None
        
        # Adjust based on score
        low, mid, high = self._adjust_for_score(
            band,
            hireability.total_score,
            hireability.confidence
        )
        
        # Get display info
        currency_symbol = CURRENCY_SYMBOLS.get(band.currency, "$")
        region_display = REGION_NAMES.get(region, region.title())
        
        # Determine percentile range
        if hireability.total_score < 40:
            percentile_low, percentile_high = 10, 25
        elif hireability.total_score < 60:
            percentile_low, percentile_high = 25, 50
        elif hireability.total_score < 80:
            percentile_low, percentile_high = 50, 75
        else:
            percentile_low, percentile_high = 75, 90
        
        return SalaryEstimate(
            low=low,
            mid=mid,
            high=high,
            currency=band.currency,
            currency_symbol=currency_symbol,
            region=region,
            region_display=region_display,
            role=role.replace("_", " ").title(),
            level=level.title(),
            percentile_low=percentile_low,
            percentile_high=percentile_high,
            confidence=hireability.confidence
        )
    
    def estimate_all_regions(
        self,
        hireability: HireabilityResult,
        role: Optional[str] = None
    ) -> dict[str, SalaryEstimate]:
        """
        Estimate salary across all available regions
        
        Returns:
            Dict mapping region code to SalaryEstimate
        """
        role = role or self.role
        estimates = {}
        
        for region in get_available_regions():
            estimate = self.estimate(hireability, region=region, role=role)
            if estimate:
                estimates[region] = estimate
        
        return estimates


def estimate_salary(
    hireability: HireabilityResult,
    region: str = "us",
    role: str = "software_engineer"
) -> SalaryEstimate | None:
    """Convenience function to estimate salary"""
    estimator = SalaryEstimator(region=region, role=role)
    return estimator.estimate(hireability)


def estimate_salary_all_regions(
    hireability: HireabilityResult,
    role: str = "software_engineer"
) -> dict[str, SalaryEstimate]:
    """Convenience function to estimate salary across all regions"""
    estimator = SalaryEstimator(role=role)
    return estimator.estimate_all_regions(hireability)

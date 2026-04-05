"""
Salary Package
Provides salary estimation functionality
"""

from .estimator import (
    SalaryEstimator,
    SalaryEstimate,
    estimate_salary,
    estimate_salary_all_regions,
)
from .regional_data import (
    SALARY_DATA,
    CURRENCY_SYMBOLS,
    REGION_NAMES,
    SalaryBand,
    get_salary_band,
    get_available_regions,
    get_available_roles,
)

__all__ = [
    "SalaryEstimator",
    "SalaryEstimate",
    "estimate_salary",
    "estimate_salary_all_regions",
    "SALARY_DATA",
    "CURRENCY_SYMBOLS",
    "REGION_NAMES",
    "SalaryBand",
    "get_salary_band",
    "get_available_regions",
    "get_available_roles",
]

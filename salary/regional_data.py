"""
Regional Salary Data
Contains salary bands by region and experience level

Data sources (conceptual - update with real data):
- levels.fyi
- Glassdoor
- LinkedIn Salary Insights
- Blind
- Various surveys

Last updated: 2024 (update this when refreshing data)
"""

from dataclasses import dataclass
from typing import Dict, Tuple


@dataclass
class SalaryBand:
    """Salary range for a given level"""
    p25: int  # 25th percentile
    p50: int  # Median
    p75: int  # 75th percentile
    p90: int  # 90th percentile
    currency: str = "USD"


# Salary bands by region -> role -> level
# Format: (p25, p50, p75, p90) in local currency

SALARY_DATA = {
    # =========================================================================
    # UNITED STATES (USD)
    # =========================================================================
    "us": {
        "software_engineer": {
            "entry": SalaryBand(70000, 85000, 100000, 120000),
            "junior": SalaryBand(85000, 105000, 125000, 150000),
            "mid": SalaryBand(110000, 135000, 165000, 200000),
            "senior": SalaryBand(150000, 185000, 230000, 280000),
            "staff": SalaryBand(200000, 250000, 320000, 400000),
            "principal": SalaryBand(280000, 350000, 450000, 600000),
        },
        "ml_engineer": {
            "entry": SalaryBand(80000, 95000, 115000, 135000),
            "junior": SalaryBand(100000, 120000, 145000, 170000),
            "mid": SalaryBand(130000, 160000, 195000, 240000),
            "senior": SalaryBand(175000, 220000, 275000, 340000),
            "staff": SalaryBand(240000, 300000, 380000, 480000),
            "principal": SalaryBand(320000, 400000, 520000, 700000),
        },
        "data_scientist": {
            "entry": SalaryBand(70000, 85000, 100000, 120000),
            "junior": SalaryBand(90000, 110000, 130000, 155000),
            "mid": SalaryBand(120000, 145000, 175000, 210000),
            "senior": SalaryBand(160000, 195000, 240000, 290000),
            "staff": SalaryBand(210000, 260000, 330000, 400000),
            "principal": SalaryBand(280000, 350000, 440000, 550000),
        },
        "ai_engineer": {
            "entry": SalaryBand(85000, 100000, 120000, 140000),
            "junior": SalaryBand(110000, 130000, 155000, 185000),
            "mid": SalaryBand(145000, 175000, 215000, 260000),
            "senior": SalaryBand(190000, 240000, 300000, 370000),
            "staff": SalaryBand(260000, 330000, 420000, 520000),
            "principal": SalaryBand(350000, 440000, 560000, 750000),
        },
        "product_manager": {
            "entry": SalaryBand(65000, 80000, 95000, 115000),
            "junior": SalaryBand(85000, 105000, 125000, 148000),
            "mid": SalaryBand(110000, 135000, 165000, 200000),
            "senior": SalaryBand(145000, 180000, 225000, 275000),
            "staff": SalaryBand(190000, 240000, 310000, 390000),
            "principal": SalaryBand(260000, 330000, 430000, 560000),
        },
        "data_analyst": {
            "entry": SalaryBand(50000, 62000, 75000, 90000),
            "junior": SalaryBand(62000, 78000, 92000, 110000),
            "mid": SalaryBand(80000, 98000, 120000, 145000),
            "senior": SalaryBand(105000, 130000, 160000, 195000),
            "staff": SalaryBand(140000, 175000, 220000, 275000),
            "principal": SalaryBand(185000, 235000, 300000, 380000),
        },
        "devops_engineer": {
            "entry": SalaryBand(72000, 88000, 105000, 125000),
            "junior": SalaryBand(90000, 110000, 132000, 158000),
            "mid": SalaryBand(115000, 142000, 172000, 210000),
            "senior": SalaryBand(155000, 192000, 238000, 290000),
            "staff": SalaryBand(205000, 258000, 330000, 410000),
            "principal": SalaryBand(285000, 360000, 460000, 600000),
        },
        "frontend_developer": {
            "entry": SalaryBand(62000, 78000, 92000, 110000),
            "junior": SalaryBand(78000, 95000, 115000, 138000),
            "mid": SalaryBand(100000, 125000, 155000, 188000),
            "senior": SalaryBand(138000, 172000, 215000, 265000),
            "staff": SalaryBand(185000, 235000, 300000, 375000),
            "principal": SalaryBand(255000, 325000, 420000, 555000),
        },
        "backend_developer": {
            "entry": SalaryBand(68000, 82000, 98000, 118000),
            "junior": SalaryBand(82000, 102000, 122000, 148000),
            "mid": SalaryBand(108000, 132000, 162000, 198000),
            "senior": SalaryBand(148000, 182000, 228000, 278000),
            "staff": SalaryBand(198000, 248000, 318000, 398000),
            "principal": SalaryBand(275000, 345000, 445000, 590000),
        },
        "full_stack_developer": {
            "entry": SalaryBand(65000, 80000, 95000, 115000),
            "junior": SalaryBand(80000, 100000, 120000, 145000),
            "mid": SalaryBand(105000, 130000, 160000, 195000),
            "senior": SalaryBand(145000, 178000, 222000, 272000),
            "staff": SalaryBand(192000, 242000, 310000, 388000),
            "principal": SalaryBand(268000, 338000, 435000, 575000),
        },
        "ux_designer": {
            "entry": SalaryBand(55000, 68000, 82000, 98000),
            "junior": SalaryBand(70000, 85000, 105000, 125000),
            "mid": SalaryBand(92000, 115000, 142000, 172000),
            "senior": SalaryBand(125000, 155000, 195000, 240000),
            "staff": SalaryBand(165000, 210000, 268000, 335000),
            "principal": SalaryBand(225000, 285000, 365000, 470000),
        },
        "cybersecurity_analyst": {
            "entry": SalaryBand(68000, 82000, 98000, 118000),
            "junior": SalaryBand(85000, 105000, 128000, 152000),
            "mid": SalaryBand(112000, 138000, 170000, 208000),
            "senior": SalaryBand(152000, 190000, 238000, 292000),
            "staff": SalaryBand(205000, 258000, 330000, 415000),
            "principal": SalaryBand(288000, 362000, 465000, 615000),
        },
        "cloud_architect": {
            "entry": SalaryBand(78000, 95000, 115000, 138000),
            "junior": SalaryBand(98000, 120000, 145000, 175000),
            "mid": SalaryBand(130000, 160000, 198000, 242000),
            "senior": SalaryBand(175000, 218000, 272000, 335000),
            "staff": SalaryBand(235000, 295000, 378000, 475000),
            "principal": SalaryBand(325000, 410000, 530000, 700000),
        },
        "qa_engineer": {
            "entry": SalaryBand(52000, 65000, 78000, 95000),
            "junior": SalaryBand(65000, 82000, 98000, 118000),
            "mid": SalaryBand(85000, 105000, 130000, 158000),
            "senior": SalaryBand(115000, 142000, 178000, 218000),
            "staff": SalaryBand(155000, 195000, 250000, 315000),
            "principal": SalaryBand(215000, 270000, 348000, 445000),
        },
    },

    # =========================================================================
    # UNITED KINGDOM (GBP)
    # =========================================================================
    "uk": {
        "software_engineer": {
            "entry": SalaryBand(30000, 38000, 45000, 55000, "GBP"),
            "junior": SalaryBand(40000, 50000, 60000, 72000, "GBP"),
            "mid": SalaryBand(55000, 68000, 82000, 95000, "GBP"),
            "senior": SalaryBand(75000, 90000, 110000, 130000, "GBP"),
            "staff": SalaryBand(100000, 125000, 155000, 190000, "GBP"),
            "principal": SalaryBand(130000, 165000, 210000, 280000, "GBP"),
        },
        "ml_engineer": {
            "entry": SalaryBand(35000, 42000, 52000, 62000, "GBP"),
            "junior": SalaryBand(48000, 58000, 70000, 85000, "GBP"),
            "mid": SalaryBand(65000, 80000, 98000, 115000, "GBP"),
            "senior": SalaryBand(90000, 110000, 135000, 165000, "GBP"),
            "staff": SalaryBand(120000, 150000, 190000, 240000, "GBP"),
            "principal": SalaryBand(160000, 200000, 260000, 340000, "GBP"),
        },
        "data_scientist": {
            "entry": SalaryBand(32000, 40000, 48000, 58000, "GBP"),
            "junior": SalaryBand(42000, 52000, 62000, 75000, "GBP"),
            "mid": SalaryBand(58000, 72000, 88000, 105000, "GBP"),
            "senior": SalaryBand(80000, 98000, 120000, 145000, "GBP"),
            "staff": SalaryBand(105000, 130000, 165000, 200000, "GBP"),
            "principal": SalaryBand(140000, 175000, 225000, 290000, "GBP"),
        },
        "ai_engineer": {
            "entry": SalaryBand(38000, 46000, 55000, 65000, "GBP"),
            "junior": SalaryBand(52000, 62000, 75000, 90000, "GBP"),
            "mid": SalaryBand(70000, 85000, 105000, 125000, "GBP"),
            "senior": SalaryBand(95000, 118000, 145000, 175000, "GBP"),
            "staff": SalaryBand(130000, 160000, 205000, 260000, "GBP"),
            "principal": SalaryBand(170000, 215000, 280000, 360000, "GBP"),
        },
        "product_manager": {
            "entry": SalaryBand(28000, 35000, 42000, 52000, "GBP"),
            "junior": SalaryBand(38000, 48000, 58000, 70000, "GBP"),
            "mid": SalaryBand(52000, 65000, 80000, 95000, "GBP"),
            "senior": SalaryBand(72000, 88000, 108000, 130000, "GBP"),
            "staff": SalaryBand(95000, 120000, 150000, 185000, "GBP"),
            "principal": SalaryBand(125000, 158000, 205000, 270000, "GBP"),
        },
        "data_analyst": {
            "entry": SalaryBand(25000, 30000, 36000, 42000, "GBP"),
            "junior": SalaryBand(30000, 38000, 45000, 55000, "GBP"),
            "mid": SalaryBand(40000, 50000, 62000, 75000, "GBP"),
            "senior": SalaryBand(55000, 68000, 82000, 100000, "GBP"),
            "staff": SalaryBand(72000, 90000, 115000, 142000, "GBP"),
            "principal": SalaryBand(95000, 120000, 155000, 200000, "GBP"),
        },
        "devops_engineer": {
            "entry": SalaryBand(32000, 40000, 48000, 58000, "GBP"),
            "junior": SalaryBand(42000, 52000, 65000, 78000, "GBP"),
            "mid": SalaryBand(58000, 72000, 88000, 105000, "GBP"),
            "senior": SalaryBand(78000, 95000, 118000, 142000, "GBP"),
            "staff": SalaryBand(105000, 132000, 165000, 205000, "GBP"),
            "principal": SalaryBand(138000, 175000, 225000, 295000, "GBP"),
        },
        "frontend_developer": {
            "entry": SalaryBand(28000, 35000, 42000, 50000, "GBP"),
            "junior": SalaryBand(35000, 45000, 55000, 65000, "GBP"),
            "mid": SalaryBand(50000, 62000, 75000, 88000, "GBP"),
            "senior": SalaryBand(68000, 82000, 102000, 122000, "GBP"),
            "staff": SalaryBand(92000, 115000, 145000, 178000, "GBP"),
            "principal": SalaryBand(120000, 152000, 198000, 260000, "GBP"),
        },
        "backend_developer": {
            "entry": SalaryBand(30000, 37000, 44000, 52000, "GBP"),
            "junior": SalaryBand(38000, 48000, 58000, 70000, "GBP"),
            "mid": SalaryBand(52000, 65000, 80000, 92000, "GBP"),
            "senior": SalaryBand(72000, 88000, 108000, 128000, "GBP"),
            "staff": SalaryBand(98000, 122000, 152000, 188000, "GBP"),
            "principal": SalaryBand(128000, 162000, 208000, 275000, "GBP"),
        },
        "full_stack_developer": {
            "entry": SalaryBand(29000, 36000, 43000, 52000, "GBP"),
            "junior": SalaryBand(37000, 47000, 57000, 68000, "GBP"),
            "mid": SalaryBand(52000, 64000, 78000, 92000, "GBP"),
            "senior": SalaryBand(70000, 86000, 105000, 126000, "GBP"),
            "staff": SalaryBand(96000, 120000, 150000, 185000, "GBP"),
            "principal": SalaryBand(126000, 160000, 205000, 272000, "GBP"),
        },
        "ux_designer": {
            "entry": SalaryBand(25000, 32000, 38000, 45000, "GBP"),
            "junior": SalaryBand(32000, 40000, 50000, 60000, "GBP"),
            "mid": SalaryBand(45000, 55000, 68000, 82000, "GBP"),
            "senior": SalaryBand(62000, 78000, 95000, 115000, "GBP"),
            "staff": SalaryBand(82000, 105000, 135000, 168000, "GBP"),
            "principal": SalaryBand(110000, 140000, 180000, 235000, "GBP"),
        },
        "cybersecurity_analyst": {
            "entry": SalaryBand(30000, 38000, 45000, 55000, "GBP"),
            "junior": SalaryBand(40000, 50000, 62000, 75000, "GBP"),
            "mid": SalaryBand(55000, 70000, 85000, 102000, "GBP"),
            "senior": SalaryBand(78000, 95000, 118000, 142000, "GBP"),
            "staff": SalaryBand(105000, 132000, 168000, 210000, "GBP"),
            "principal": SalaryBand(140000, 178000, 228000, 300000, "GBP"),
        },
        "cloud_architect": {
            "entry": SalaryBand(35000, 42000, 52000, 62000, "GBP"),
            "junior": SalaryBand(48000, 58000, 72000, 85000, "GBP"),
            "mid": SalaryBand(65000, 80000, 100000, 118000, "GBP"),
            "senior": SalaryBand(90000, 112000, 138000, 168000, "GBP"),
            "staff": SalaryBand(120000, 150000, 192000, 242000, "GBP"),
            "principal": SalaryBand(162000, 205000, 265000, 348000, "GBP"),
        },
        "qa_engineer": {
            "entry": SalaryBand(25000, 30000, 36000, 42000, "GBP"),
            "junior": SalaryBand(30000, 38000, 46000, 55000, "GBP"),
            "mid": SalaryBand(42000, 52000, 65000, 78000, "GBP"),
            "senior": SalaryBand(58000, 72000, 88000, 108000, "GBP"),
            "staff": SalaryBand(78000, 98000, 125000, 158000, "GBP"),
            "principal": SalaryBand(105000, 135000, 175000, 225000, "GBP"),
        },
    },

    # =========================================================================
    # GERMANY (EUR)
    # =========================================================================
    "germany": {
        "software_engineer": {
            "entry": SalaryBand(45000, 52000, 60000, 70000, "EUR"),
            "junior": SalaryBand(52000, 62000, 72000, 85000, "EUR"),
            "mid": SalaryBand(65000, 78000, 92000, 108000, "EUR"),
            "senior": SalaryBand(85000, 100000, 120000, 145000, "EUR"),
            "staff": SalaryBand(110000, 135000, 165000, 200000, "EUR"),
            "principal": SalaryBand(140000, 175000, 220000, 280000, "EUR"),
        },
        "ml_engineer": {
            "entry": SalaryBand(50000, 58000, 68000, 80000, "EUR"),
            "junior": SalaryBand(60000, 72000, 85000, 100000, "EUR"),
            "mid": SalaryBand(78000, 92000, 110000, 130000, "EUR"),
            "senior": SalaryBand(100000, 120000, 145000, 175000, "EUR"),
            "staff": SalaryBand(130000, 160000, 200000, 250000, "EUR"),
            "principal": SalaryBand(170000, 210000, 270000, 350000, "EUR"),
        },
        "data_scientist": {
            "entry": SalaryBand(45000, 54000, 62000, 72000, "EUR"),
            "junior": SalaryBand(55000, 65000, 76000, 88000, "EUR"),
            "mid": SalaryBand(70000, 82000, 98000, 115000, "EUR"),
            "senior": SalaryBand(90000, 108000, 130000, 155000, "EUR"),
            "staff": SalaryBand(115000, 142000, 175000, 215000, "EUR"),
            "principal": SalaryBand(150000, 185000, 235000, 300000, "EUR"),
        },
        "ai_engineer": {
            "entry": SalaryBand(52000, 62000, 72000, 85000, "EUR"),
            "junior": SalaryBand(65000, 78000, 92000, 108000, "EUR"),
            "mid": SalaryBand(85000, 100000, 120000, 142000, "EUR"),
            "senior": SalaryBand(110000, 132000, 160000, 195000, "EUR"),
            "staff": SalaryBand(145000, 178000, 220000, 275000, "EUR"),
            "principal": SalaryBand(185000, 230000, 295000, 380000, "EUR"),
        },
        "product_manager": {
            "entry": SalaryBand(42000, 50000, 58000, 68000, "EUR"),
            "junior": SalaryBand(50000, 60000, 70000, 82000, "EUR"),
            "mid": SalaryBand(62000, 75000, 90000, 105000, "EUR"),
            "senior": SalaryBand(82000, 98000, 118000, 142000, "EUR"),
            "staff": SalaryBand(105000, 130000, 162000, 198000, "EUR"),
            "principal": SalaryBand(135000, 168000, 215000, 275000, "EUR"),
        },
        "data_analyst": {
            "entry": SalaryBand(35000, 42000, 48000, 55000, "EUR"),
            "junior": SalaryBand(42000, 50000, 58000, 68000, "EUR"),
            "mid": SalaryBand(52000, 62000, 75000, 88000, "EUR"),
            "senior": SalaryBand(68000, 82000, 98000, 118000, "EUR"),
            "staff": SalaryBand(88000, 108000, 135000, 168000, "EUR"),
            "principal": SalaryBand(115000, 142000, 180000, 230000, "EUR"),
        },
        "devops_engineer": {
            "entry": SalaryBand(48000, 55000, 65000, 75000, "EUR"),
            "junior": SalaryBand(55000, 65000, 78000, 92000, "EUR"),
            "mid": SalaryBand(70000, 82000, 98000, 118000, "EUR"),
            "senior": SalaryBand(90000, 108000, 130000, 158000, "EUR"),
            "staff": SalaryBand(118000, 145000, 178000, 218000, "EUR"),
            "principal": SalaryBand(152000, 188000, 238000, 308000, "EUR"),
        },
        "frontend_developer": {
            "entry": SalaryBand(40000, 48000, 55000, 65000, "EUR"),
            "junior": SalaryBand(48000, 57000, 66000, 78000, "EUR"),
            "mid": SalaryBand(60000, 72000, 85000, 100000, "EUR"),
            "senior": SalaryBand(78000, 92000, 112000, 135000, "EUR"),
            "staff": SalaryBand(102000, 125000, 155000, 188000, "EUR"),
            "principal": SalaryBand(130000, 162000, 205000, 265000, "EUR"),
        },
        "backend_developer": {
            "entry": SalaryBand(44000, 50000, 58000, 68000, "EUR"),
            "junior": SalaryBand(50000, 60000, 70000, 82000, "EUR"),
            "mid": SalaryBand(62000, 76000, 90000, 105000, "EUR"),
            "senior": SalaryBand(82000, 98000, 118000, 142000, "EUR"),
            "staff": SalaryBand(108000, 132000, 162000, 198000, "EUR"),
            "principal": SalaryBand(138000, 172000, 218000, 278000, "EUR"),
        },
        "full_stack_developer": {
            "entry": SalaryBand(42000, 50000, 57000, 67000, "EUR"),
            "junior": SalaryBand(50000, 59000, 68000, 80000, "EUR"),
            "mid": SalaryBand(62000, 74000, 88000, 104000, "EUR"),
            "senior": SalaryBand(80000, 96000, 116000, 140000, "EUR"),
            "staff": SalaryBand(106000, 130000, 160000, 196000, "EUR"),
            "principal": SalaryBand(136000, 168000, 215000, 275000, "EUR"),
        },
        "ux_designer": {
            "entry": SalaryBand(35000, 42000, 48000, 55000, "EUR"),
            "junior": SalaryBand(42000, 50000, 58000, 68000, "EUR"),
            "mid": SalaryBand(52000, 62000, 75000, 88000, "EUR"),
            "senior": SalaryBand(68000, 82000, 98000, 118000, "EUR"),
            "staff": SalaryBand(88000, 108000, 135000, 165000, "EUR"),
            "principal": SalaryBand(115000, 142000, 182000, 235000, "EUR"),
        },
        "cybersecurity_analyst": {
            "entry": SalaryBand(45000, 52000, 62000, 72000, "EUR"),
            "junior": SalaryBand(55000, 65000, 78000, 90000, "EUR"),
            "mid": SalaryBand(68000, 82000, 98000, 118000, "EUR"),
            "senior": SalaryBand(90000, 108000, 132000, 160000, "EUR"),
            "staff": SalaryBand(118000, 148000, 182000, 225000, "EUR"),
            "principal": SalaryBand(155000, 195000, 248000, 320000, "EUR"),
        },
        "cloud_architect": {
            "entry": SalaryBand(50000, 60000, 70000, 82000, "EUR"),
            "junior": SalaryBand(62000, 75000, 88000, 105000, "EUR"),
            "mid": SalaryBand(80000, 95000, 115000, 138000, "EUR"),
            "senior": SalaryBand(105000, 128000, 155000, 188000, "EUR"),
            "staff": SalaryBand(138000, 170000, 212000, 262000, "EUR"),
            "principal": SalaryBand(180000, 225000, 288000, 370000, "EUR"),
        },
        "qa_engineer": {
            "entry": SalaryBand(35000, 40000, 46000, 52000, "EUR"),
            "junior": SalaryBand(40000, 48000, 55000, 65000, "EUR"),
            "mid": SalaryBand(50000, 60000, 72000, 85000, "EUR"),
            "senior": SalaryBand(65000, 78000, 95000, 115000, "EUR"),
            "staff": SalaryBand(85000, 105000, 132000, 162000, "EUR"),
            "principal": SalaryBand(112000, 140000, 178000, 228000, "EUR"),
        },
    },

    # =========================================================================
    # INDIA (INR)
    # =========================================================================
    "india": {
        "software_engineer": {
            "entry": SalaryBand(400000, 600000, 800000, 1200000, "INR"),
            "junior": SalaryBand(700000, 1000000, 1400000, 2000000, "INR"),
            "mid": SalaryBand(1200000, 1800000, 2500000, 3500000, "INR"),
            "senior": SalaryBand(2200000, 3200000, 4500000, 6000000, "INR"),
            "staff": SalaryBand(4000000, 5500000, 7500000, 10000000, "INR"),
            "principal": SalaryBand(6000000, 8500000, 12000000, 18000000, "INR"),
        },
        "ml_engineer": {
            "entry": SalaryBand(500000, 750000, 1000000, 1500000, "INR"),
            "junior": SalaryBand(900000, 1300000, 1800000, 2500000, "INR"),
            "mid": SalaryBand(1600000, 2300000, 3200000, 4500000, "INR"),
            "senior": SalaryBand(2800000, 4000000, 5500000, 7500000, "INR"),
            "staff": SalaryBand(5000000, 7000000, 9500000, 13000000, "INR"),
            "principal": SalaryBand(8000000, 11000000, 15000000, 22000000, "INR"),
        },
        "data_scientist": {
            "entry": SalaryBand(450000, 650000, 900000, 1300000, "INR"),
            "junior": SalaryBand(800000, 1150000, 1600000, 2200000, "INR"),
            "mid": SalaryBand(1400000, 2000000, 2800000, 4000000, "INR"),
            "senior": SalaryBand(2500000, 3500000, 4800000, 6500000, "INR"),
            "staff": SalaryBand(4500000, 6200000, 8500000, 11500000, "INR"),
            "principal": SalaryBand(7000000, 9500000, 13000000, 19000000, "INR"),
        },
        "ai_engineer": {
            "entry": SalaryBand(550000, 800000, 1100000, 1600000, "INR"),
            "junior": SalaryBand(1000000, 1450000, 2000000, 2800000, "INR"),
            "mid": SalaryBand(1800000, 2600000, 3600000, 5000000, "INR"),
            "senior": SalaryBand(3200000, 4500000, 6200000, 8500000, "INR"),
            "staff": SalaryBand(5500000, 7800000, 10500000, 14500000, "INR"),
            "principal": SalaryBand(9000000, 12500000, 17000000, 25000000, "INR"),
        },
        "product_manager": {
            "entry": SalaryBand(400000, 600000, 800000, 1100000, "INR"),
            "junior": SalaryBand(700000, 1000000, 1400000, 1900000, "INR"),
            "mid": SalaryBand(1200000, 1700000, 2400000, 3400000, "INR"),
            "senior": SalaryBand(2100000, 3000000, 4200000, 5800000, "INR"),
            "staff": SalaryBand(3800000, 5200000, 7200000, 9800000, "INR"),
            "principal": SalaryBand(5800000, 8000000, 11000000, 16000000, "INR"),
        },
        "data_analyst": {
            "entry": SalaryBand(300000, 420000, 580000, 800000, "INR"),
            "junior": SalaryBand(500000, 700000, 1000000, 1400000, "INR"),
            "mid": SalaryBand(850000, 1250000, 1800000, 2500000, "INR"),
            "senior": SalaryBand(1500000, 2200000, 3100000, 4200000, "INR"),
            "staff": SalaryBand(2800000, 3800000, 5200000, 7000000, "INR"),
            "principal": SalaryBand(4200000, 5800000, 8000000, 11000000, "INR"),
        },
        "devops_engineer": {
            "entry": SalaryBand(450000, 650000, 900000, 1300000, "INR"),
            "junior": SalaryBand(800000, 1100000, 1500000, 2200000, "INR"),
            "mid": SalaryBand(1400000, 2000000, 2800000, 3800000, "INR"),
            "senior": SalaryBand(2500000, 3500000, 4800000, 6500000, "INR"),
            "staff": SalaryBand(4200000, 5800000, 8000000, 10500000, "INR"),
            "principal": SalaryBand(6500000, 9000000, 12500000, 18000000, "INR"),
        },
        "frontend_developer": {
            "entry": SalaryBand(350000, 500000, 700000, 1000000, "INR"),
            "junior": SalaryBand(600000, 850000, 1200000, 1700000, "INR"),
            "mid": SalaryBand(1000000, 1500000, 2200000, 3000000, "INR"),
            "senior": SalaryBand(1900000, 2800000, 3800000, 5200000, "INR"),
            "staff": SalaryBand(3500000, 4800000, 6500000, 8800000, "INR"),
            "principal": SalaryBand(5200000, 7200000, 10000000, 15000000, "INR"),
        },
        "backend_developer": {
            "entry": SalaryBand(380000, 560000, 780000, 1100000, "INR"),
            "junior": SalaryBand(650000, 950000, 1300000, 1900000, "INR"),
            "mid": SalaryBand(1100000, 1700000, 2400000, 3300000, "INR"),
            "senior": SalaryBand(2100000, 3000000, 4200000, 5800000, "INR"),
            "staff": SalaryBand(3800000, 5200000, 7200000, 9800000, "INR"),
            "principal": SalaryBand(5800000, 8000000, 11000000, 17000000, "INR"),
        },
        "full_stack_developer": {
            "entry": SalaryBand(370000, 540000, 750000, 1050000, "INR"),
            "junior": SalaryBand(630000, 900000, 1250000, 1800000, "INR"),
            "mid": SalaryBand(1050000, 1600000, 2300000, 3200000, "INR"),
            "senior": SalaryBand(2000000, 2900000, 4000000, 5500000, "INR"),
            "staff": SalaryBand(3700000, 5000000, 7000000, 9500000, "INR"),
            "principal": SalaryBand(5500000, 7800000, 10800000, 16000000, "INR"),
        },
        "ux_designer": {
            "entry": SalaryBand(300000, 450000, 620000, 850000, "INR"),
            "junior": SalaryBand(500000, 720000, 1000000, 1400000, "INR"),
            "mid": SalaryBand(850000, 1250000, 1800000, 2500000, "INR"),
            "senior": SalaryBand(1500000, 2200000, 3000000, 4200000, "INR"),
            "staff": SalaryBand(2800000, 3800000, 5200000, 7200000, "INR"),
            "principal": SalaryBand(4200000, 5800000, 8000000, 11500000, "INR"),
        },
        "cybersecurity_analyst": {
            "entry": SalaryBand(400000, 600000, 850000, 1200000, "INR"),
            "junior": SalaryBand(750000, 1050000, 1500000, 2100000, "INR"),
            "mid": SalaryBand(1300000, 1900000, 2700000, 3800000, "INR"),
            "senior": SalaryBand(2400000, 3400000, 4700000, 6500000, "INR"),
            "staff": SalaryBand(4200000, 5800000, 8000000, 11000000, "INR"),
            "principal": SalaryBand(6500000, 9000000, 12500000, 18000000, "INR"),
        },
        "cloud_architect": {
            "entry": SalaryBand(500000, 750000, 1050000, 1500000, "INR"),
            "junior": SalaryBand(900000, 1300000, 1800000, 2500000, "INR"),
            "mid": SalaryBand(1600000, 2300000, 3200000, 4500000, "INR"),
            "senior": SalaryBand(2800000, 4000000, 5500000, 7500000, "INR"),
            "staff": SalaryBand(5000000, 7000000, 9500000, 13000000, "INR"),
            "principal": SalaryBand(8000000, 11000000, 15000000, 22000000, "INR"),
        },
        "qa_engineer": {
            "entry": SalaryBand(280000, 400000, 550000, 750000, "INR"),
            "junior": SalaryBand(450000, 650000, 900000, 1300000, "INR"),
            "mid": SalaryBand(800000, 1150000, 1600000, 2200000, "INR"),
            "senior": SalaryBand(1400000, 2000000, 2800000, 3800000, "INR"),
            "staff": SalaryBand(2500000, 3500000, 4800000, 6500000, "INR"),
            "principal": SalaryBand(3800000, 5200000, 7200000, 10000000, "INR"),
        },
    },

    # =========================================================================
    # CANADA (CAD)
    # =========================================================================
    "canada": {
        "software_engineer": {
            "entry": SalaryBand(60000, 72000, 85000, 100000, "CAD"),
            "junior": SalaryBand(75000, 90000, 108000, 128000, "CAD"),
            "mid": SalaryBand(95000, 115000, 140000, 170000, "CAD"),
            "senior": SalaryBand(130000, 160000, 195000, 240000, "CAD"),
            "staff": SalaryBand(175000, 215000, 270000, 340000, "CAD"),
            "principal": SalaryBand(230000, 290000, 370000, 480000, "CAD"),
        },
        "ml_engineer": {
            "entry": SalaryBand(70000, 82000, 98000, 115000, "CAD"),
            "junior": SalaryBand(88000, 105000, 125000, 150000, "CAD"),
            "mid": SalaryBand(115000, 140000, 170000, 205000, "CAD"),
            "senior": SalaryBand(155000, 190000, 235000, 290000, "CAD"),
            "staff": SalaryBand(210000, 260000, 330000, 420000, "CAD"),
            "principal": SalaryBand(280000, 350000, 450000, 580000, "CAD"),
        },
        "data_scientist": {
            "entry": SalaryBand(62000, 75000, 88000, 105000, "CAD"),
            "junior": SalaryBand(78000, 94000, 112000, 135000, "CAD"),
            "mid": SalaryBand(100000, 122000, 148000, 180000, "CAD"),
            "senior": SalaryBand(138000, 168000, 205000, 250000, "CAD"),
            "staff": SalaryBand(185000, 228000, 285000, 360000, "CAD"),
            "principal": SalaryBand(245000, 305000, 390000, 500000, "CAD"),
        },
        "ai_engineer": {
            "entry": SalaryBand(75000, 88000, 105000, 125000, "CAD"),
            "junior": SalaryBand(95000, 115000, 138000, 165000, "CAD"),
            "mid": SalaryBand(125000, 152000, 185000, 225000, "CAD"),
            "senior": SalaryBand(170000, 208000, 255000, 315000, "CAD"),
            "staff": SalaryBand(230000, 285000, 360000, 455000, "CAD"),
            "principal": SalaryBand(305000, 380000, 490000, 630000, "CAD"),
        },
        "product_manager": {
            "entry": SalaryBand(58000, 70000, 82000, 98000, "CAD"),
            "junior": SalaryBand(72000, 88000, 105000, 125000, "CAD"),
            "mid": SalaryBand(92000, 112000, 138000, 168000, "CAD"),
            "senior": SalaryBand(125000, 155000, 192000, 235000, "CAD"),
            "staff": SalaryBand(168000, 208000, 262000, 330000, "CAD"),
            "principal": SalaryBand(222000, 278000, 358000, 462000, "CAD"),
        },
        "data_analyst": {
            "entry": SalaryBand(45000, 55000, 65000, 78000, "CAD"),
            "junior": SalaryBand(55000, 68000, 82000, 98000, "CAD"),
            "mid": SalaryBand(70000, 85000, 105000, 128000, "CAD"),
            "senior": SalaryBand(92000, 115000, 142000, 172000, "CAD"),
            "staff": SalaryBand(125000, 155000, 195000, 245000, "CAD"),
            "principal": SalaryBand(165000, 208000, 268000, 342000, "CAD"),
        },
        "devops_engineer": {
            "entry": SalaryBand(62000, 75000, 90000, 108000, "CAD"),
            "junior": SalaryBand(78000, 95000, 115000, 138000, "CAD"),
            "mid": SalaryBand(100000, 122000, 148000, 182000, "CAD"),
            "senior": SalaryBand(138000, 168000, 208000, 255000, "CAD"),
            "staff": SalaryBand(185000, 228000, 288000, 362000, "CAD"),
            "principal": SalaryBand(245000, 308000, 395000, 512000, "CAD"),
        },
        "frontend_developer": {
            "entry": SalaryBand(52000, 65000, 78000, 92000, "CAD"),
            "junior": SalaryBand(65000, 80000, 98000, 118000, "CAD"),
            "mid": SalaryBand(85000, 105000, 130000, 158000, "CAD"),
            "senior": SalaryBand(118000, 145000, 182000, 225000, "CAD"),
            "staff": SalaryBand(158000, 198000, 252000, 318000, "CAD"),
            "principal": SalaryBand(212000, 268000, 348000, 452000, "CAD"),
        },
        "backend_developer": {
            "entry": SalaryBand(58000, 70000, 82000, 98000, "CAD"),
            "junior": SalaryBand(72000, 88000, 105000, 125000, "CAD"),
            "mid": SalaryBand(92000, 112000, 138000, 168000, "CAD"),
            "senior": SalaryBand(128000, 158000, 192000, 238000, "CAD"),
            "staff": SalaryBand(172000, 212000, 268000, 338000, "CAD"),
            "principal": SalaryBand(225000, 285000, 365000, 475000, "CAD"),
        },
        "full_stack_developer": {
            "entry": SalaryBand(55000, 68000, 80000, 95000, "CAD"),
            "junior": SalaryBand(68000, 85000, 102000, 122000, "CAD"),
            "mid": SalaryBand(90000, 108000, 135000, 165000, "CAD"),
            "senior": SalaryBand(125000, 152000, 188000, 232000, "CAD"),
            "staff": SalaryBand(165000, 205000, 262000, 330000, "CAD"),
            "principal": SalaryBand(220000, 278000, 358000, 465000, "CAD"),
        },
        "ux_designer": {
            "entry": SalaryBand(48000, 58000, 68000, 82000, "CAD"),
            "junior": SalaryBand(58000, 72000, 88000, 105000, "CAD"),
            "mid": SalaryBand(78000, 95000, 118000, 142000, "CAD"),
            "senior": SalaryBand(105000, 130000, 162000, 198000, "CAD"),
            "staff": SalaryBand(142000, 178000, 225000, 282000, "CAD"),
            "principal": SalaryBand(188000, 238000, 308000, 398000, "CAD"),
        },
        "cybersecurity_analyst": {
            "entry": SalaryBand(58000, 72000, 85000, 102000, "CAD"),
            "junior": SalaryBand(75000, 92000, 112000, 135000, "CAD"),
            "mid": SalaryBand(98000, 120000, 148000, 180000, "CAD"),
            "senior": SalaryBand(135000, 165000, 205000, 252000, "CAD"),
            "staff": SalaryBand(180000, 225000, 288000, 362000, "CAD"),
            "principal": SalaryBand(240000, 302000, 390000, 508000, "CAD"),
        },
        "cloud_architect": {
            "entry": SalaryBand(68000, 82000, 98000, 118000, "CAD"),
            "junior": SalaryBand(88000, 108000, 130000, 155000, "CAD"),
            "mid": SalaryBand(115000, 142000, 172000, 212000, "CAD"),
            "senior": SalaryBand(158000, 195000, 242000, 298000, "CAD"),
            "staff": SalaryBand(215000, 268000, 340000, 432000, "CAD"),
            "principal": SalaryBand(288000, 362000, 465000, 602000, "CAD"),
        },
        "qa_engineer": {
            "entry": SalaryBand(45000, 55000, 65000, 78000, "CAD"),
            "junior": SalaryBand(55000, 68000, 82000, 98000, "CAD"),
            "mid": SalaryBand(72000, 88000, 108000, 132000, "CAD"),
            "senior": SalaryBand(98000, 120000, 148000, 182000, "CAD"),
            "staff": SalaryBand(132000, 165000, 210000, 265000, "CAD"),
            "principal": SalaryBand(178000, 225000, 290000, 375000, "CAD"),
        },
    },

    # =========================================================================
    # AUSTRALIA (AUD)
    # =========================================================================
    "australia": {
        "software_engineer": {
            "entry": SalaryBand(65000, 78000, 92000, 110000, "AUD"),
            "junior": SalaryBand(80000, 95000, 115000, 138000, "AUD"),
            "mid": SalaryBand(105000, 125000, 150000, 180000, "AUD"),
            "senior": SalaryBand(140000, 170000, 205000, 250000, "AUD"),
            "staff": SalaryBand(185000, 230000, 290000, 360000, "AUD"),
            "principal": SalaryBand(250000, 310000, 400000, 520000, "AUD"),
        },
        "ml_engineer": {
            "entry": SalaryBand(75000, 90000, 108000, 128000, "AUD"),
            "junior": SalaryBand(95000, 115000, 138000, 165000, "AUD"),
            "mid": SalaryBand(125000, 150000, 182000, 220000, "AUD"),
            "senior": SalaryBand(165000, 200000, 245000, 300000, "AUD"),
            "staff": SalaryBand(220000, 275000, 350000, 440000, "AUD"),
            "principal": SalaryBand(300000, 375000, 480000, 620000, "AUD"),
        },
        "data_scientist": {
            "entry": SalaryBand(68000, 82000, 98000, 118000, "AUD"),
            "junior": SalaryBand(85000, 102000, 122000, 148000, "AUD"),
            "mid": SalaryBand(112000, 135000, 162000, 195000, "AUD"),
            "senior": SalaryBand(150000, 182000, 220000, 268000, "AUD"),
            "staff": SalaryBand(200000, 248000, 310000, 390000, "AUD"),
            "principal": SalaryBand(268000, 335000, 430000, 550000, "AUD"),
        },
        "ai_engineer": {
            "entry": SalaryBand(80000, 95000, 115000, 138000, "AUD"),
            "junior": SalaryBand(102000, 122000, 148000, 178000, "AUD"),
            "mid": SalaryBand(135000, 162000, 198000, 240000, "AUD"),
            "senior": SalaryBand(180000, 218000, 268000, 328000, "AUD"),
            "staff": SalaryBand(242000, 300000, 380000, 480000, "AUD"),
            "principal": SalaryBand(325000, 405000, 520000, 680000, "AUD"),
        },
        "product_manager": {
            "entry": SalaryBand(60000, 72000, 85000, 102000, "AUD"),
            "junior": SalaryBand(75000, 90000, 108000, 130000, "AUD"),
            "mid": SalaryBand(100000, 120000, 145000, 175000, "AUD"),
            "senior": SalaryBand(135000, 165000, 200000, 245000, "AUD"),
            "staff": SalaryBand(178000, 222000, 280000, 352000, "AUD"),
            "principal": SalaryBand(240000, 300000, 388000, 505000, "AUD"),
        },
        "data_analyst": {
            "entry": SalaryBand(52000, 62000, 72000, 85000, "AUD"),
            "junior": SalaryBand(62000, 75000, 90000, 108000, "AUD"),
            "mid": SalaryBand(82000, 100000, 120000, 145000, "AUD"),
            "senior": SalaryBand(108000, 132000, 162000, 198000, "AUD"),
            "staff": SalaryBand(145000, 180000, 228000, 285000, "AUD"),
            "principal": SalaryBand(192000, 242000, 310000, 398000, "AUD"),
        },
        "devops_engineer": {
            "entry": SalaryBand(68000, 82000, 98000, 118000, "AUD"),
            "junior": SalaryBand(85000, 102000, 122000, 148000, "AUD"),
            "mid": SalaryBand(112000, 135000, 162000, 198000, "AUD"),
            "senior": SalaryBand(148000, 180000, 220000, 268000, "AUD"),
            "staff": SalaryBand(198000, 245000, 310000, 388000, "AUD"),
            "principal": SalaryBand(268000, 335000, 430000, 558000, "AUD"),
        },
        "frontend_developer": {
            "entry": SalaryBand(58000, 70000, 82000, 98000, "AUD"),
            "junior": SalaryBand(72000, 85000, 105000, 125000, "AUD"),
            "mid": SalaryBand(95000, 115000, 140000, 168000, "AUD"),
            "senior": SalaryBand(128000, 158000, 192000, 235000, "AUD"),
            "staff": SalaryBand(172000, 215000, 272000, 340000, "AUD"),
            "principal": SalaryBand(232000, 292000, 378000, 492000, "AUD"),
        },
        "backend_developer": {
            "entry": SalaryBand(62000, 75000, 88000, 105000, "AUD"),
            "junior": SalaryBand(78000, 92000, 112000, 135000, "AUD"),
            "mid": SalaryBand(102000, 122000, 148000, 178000, "AUD"),
            "senior": SalaryBand(138000, 168000, 205000, 248000, "AUD"),
            "staff": SalaryBand(182000, 228000, 288000, 358000, "AUD"),
            "principal": SalaryBand(248000, 308000, 398000, 515000, "AUD"),
        },
        "full_stack_developer": {
            "entry": SalaryBand(60000, 72000, 85000, 102000, "AUD"),
            "junior": SalaryBand(75000, 90000, 108000, 130000, "AUD"),
            "mid": SalaryBand(100000, 120000, 145000, 175000, "AUD"),
            "senior": SalaryBand(135000, 165000, 200000, 242000, "AUD"),
            "staff": SalaryBand(178000, 222000, 282000, 352000, "AUD"),
            "principal": SalaryBand(242000, 302000, 390000, 508000, "AUD"),
        },
        "ux_designer": {
            "entry": SalaryBand(52000, 62000, 72000, 85000, "AUD"),
            "junior": SalaryBand(62000, 78000, 92000, 112000, "AUD"),
            "mid": SalaryBand(85000, 105000, 128000, 155000, "AUD"),
            "senior": SalaryBand(115000, 142000, 175000, 215000, "AUD"),
            "staff": SalaryBand(155000, 195000, 248000, 312000, "AUD"),
            "principal": SalaryBand(208000, 262000, 338000, 438000, "AUD"),
        },
        "cybersecurity_analyst": {
            "entry": SalaryBand(65000, 78000, 92000, 112000, "AUD"),
            "junior": SalaryBand(82000, 98000, 120000, 145000, "AUD"),
            "mid": SalaryBand(108000, 132000, 162000, 198000, "AUD"),
            "senior": SalaryBand(148000, 182000, 222000, 272000, "AUD"),
            "staff": SalaryBand(198000, 248000, 318000, 398000, "AUD"),
            "principal": SalaryBand(268000, 338000, 435000, 565000, "AUD"),
        },
        "cloud_architect": {
            "entry": SalaryBand(72000, 88000, 105000, 128000, "AUD"),
            "junior": SalaryBand(92000, 112000, 135000, 162000, "AUD"),
            "mid": SalaryBand(122000, 148000, 182000, 222000, "AUD"),
            "senior": SalaryBand(165000, 202000, 248000, 305000, "AUD"),
            "staff": SalaryBand(222000, 278000, 355000, 448000, "AUD"),
            "principal": SalaryBand(302000, 378000, 488000, 635000, "AUD"),
        },
        "qa_engineer": {
            "entry": SalaryBand(50000, 60000, 72000, 85000, "AUD"),
            "junior": SalaryBand(60000, 75000, 90000, 108000, "AUD"),
            "mid": SalaryBand(80000, 98000, 118000, 145000, "AUD"),
            "senior": SalaryBand(108000, 132000, 162000, 198000, "AUD"),
            "staff": SalaryBand(145000, 182000, 232000, 292000, "AUD"),
            "principal": SalaryBand(198000, 248000, 320000, 412000, "AUD"),
        },
    },

    # =========================================================================
    # REMOTE / GLOBAL (USD - typically 75-90% of US rates)
    # =========================================================================
    "remote_global": {
        "software_engineer": {
            "entry": SalaryBand(55000, 68000, 82000, 98000),
            "junior": SalaryBand(70000, 88000, 105000, 128000),
            "mid": SalaryBand(92000, 115000, 142000, 175000),
            "senior": SalaryBand(128000, 160000, 200000, 250000),
            "staff": SalaryBand(175000, 220000, 280000, 360000),
            "principal": SalaryBand(245000, 310000, 400000, 540000),
        },
        "ml_engineer": {
            "entry": SalaryBand(65000, 78000, 95000, 115000),
            "junior": SalaryBand(85000, 102000, 125000, 150000),
            "mid": SalaryBand(112000, 138000, 170000, 210000),
            "senior": SalaryBand(152000, 192000, 242000, 305000),
            "staff": SalaryBand(210000, 265000, 340000, 435000),
            "principal": SalaryBand(285000, 358000, 465000, 630000),
        },
        "data_scientist": {
            "entry": SalaryBand(58000, 70000, 85000, 102000),
            "junior": SalaryBand(75000, 92000, 112000, 135000),
            "mid": SalaryBand(100000, 125000, 152000, 185000),
            "senior": SalaryBand(138000, 172000, 212000, 260000),
            "staff": SalaryBand(185000, 230000, 295000, 365000),
            "principal": SalaryBand(248000, 312000, 398000, 500000),
        },
        "ai_engineer": {
            "entry": SalaryBand(70000, 85000, 102000, 122000),
            "junior": SalaryBand(95000, 115000, 138000, 165000),
            "mid": SalaryBand(125000, 155000, 190000, 232000),
            "senior": SalaryBand(168000, 212000, 268000, 335000),
            "staff": SalaryBand(230000, 292000, 375000, 472000),
            "principal": SalaryBand(312000, 395000, 505000, 680000),
        },
        "product_manager": {
            "entry": SalaryBand(52000, 65000, 78000, 95000),
            "junior": SalaryBand(68000, 85000, 105000, 125000),
            "mid": SalaryBand(90000, 112000, 138000, 170000),
            "senior": SalaryBand(125000, 155000, 195000, 242000),
            "staff": SalaryBand(165000, 210000, 268000, 340000),
            "principal": SalaryBand(228000, 288000, 375000, 492000),
        },
        "data_analyst": {
            "entry": SalaryBand(40000, 50000, 62000, 75000),
            "junior": SalaryBand(50000, 65000, 78000, 95000),
            "mid": SalaryBand(68000, 82000, 102000, 125000),
            "senior": SalaryBand(90000, 112000, 138000, 170000),
            "staff": SalaryBand(122000, 152000, 192000, 242000),
            "principal": SalaryBand(162000, 205000, 265000, 338000),
        },
        "devops_engineer": {
            "entry": SalaryBand(58000, 72000, 85000, 105000),
            "junior": SalaryBand(75000, 92000, 112000, 135000),
            "mid": SalaryBand(98000, 120000, 148000, 182000),
            "senior": SalaryBand(135000, 168000, 208000, 255000),
            "staff": SalaryBand(180000, 228000, 290000, 365000),
            "principal": SalaryBand(248000, 315000, 405000, 530000),
        },
        "frontend_developer": {
            "entry": SalaryBand(50000, 62000, 75000, 92000),
            "junior": SalaryBand(62000, 78000, 95000, 115000),
            "mid": SalaryBand(82000, 105000, 130000, 160000),
            "senior": SalaryBand(118000, 148000, 185000, 232000),
            "staff": SalaryBand(162000, 205000, 262000, 330000),
            "principal": SalaryBand(222000, 282000, 365000, 480000),
        },
        "backend_developer": {
            "entry": SalaryBand(55000, 68000, 80000, 98000),
            "junior": SalaryBand(68000, 85000, 102000, 125000),
            "mid": SalaryBand(90000, 112000, 138000, 168000),
            "senior": SalaryBand(125000, 158000, 198000, 245000),
            "staff": SalaryBand(172000, 218000, 278000, 350000),
            "principal": SalaryBand(240000, 302000, 390000, 518000),
        },
        "full_stack_developer": {
            "entry": SalaryBand(52000, 65000, 78000, 95000),
            "junior": SalaryBand(65000, 82000, 100000, 122000),
            "mid": SalaryBand(88000, 110000, 135000, 168000),
            "senior": SalaryBand(125000, 155000, 192000, 238000),
            "staff": SalaryBand(168000, 212000, 272000, 342000),
            "principal": SalaryBand(235000, 295000, 382000, 502000),
        },
        "ux_designer": {
            "entry": SalaryBand(45000, 55000, 68000, 82000),
            "junior": SalaryBand(58000, 72000, 88000, 108000),
            "mid": SalaryBand(78000, 98000, 122000, 148000),
            "senior": SalaryBand(108000, 135000, 168000, 210000),
            "staff": SalaryBand(145000, 182000, 235000, 295000),
            "principal": SalaryBand(198000, 250000, 322000, 415000),
        },
        "cybersecurity_analyst": {
            "entry": SalaryBand(55000, 68000, 82000, 100000),
            "junior": SalaryBand(72000, 88000, 108000, 130000),
            "mid": SalaryBand(95000, 118000, 145000, 178000),
            "senior": SalaryBand(132000, 165000, 205000, 255000),
            "staff": SalaryBand(178000, 225000, 288000, 362000),
            "principal": SalaryBand(248000, 315000, 408000, 535000),
        },
        "cloud_architect": {
            "entry": SalaryBand(65000, 78000, 95000, 115000),
            "junior": SalaryBand(82000, 102000, 125000, 150000),
            "mid": SalaryBand(112000, 138000, 170000, 210000),
            "senior": SalaryBand(152000, 192000, 238000, 295000),
            "staff": SalaryBand(205000, 258000, 332000, 418000),
            "principal": SalaryBand(285000, 358000, 465000, 615000),
        },
        "qa_engineer": {
            "entry": SalaryBand(42000, 52000, 65000, 78000),
            "junior": SalaryBand(52000, 68000, 82000, 100000),
            "mid": SalaryBand(72000, 88000, 110000, 135000),
            "senior": SalaryBand(98000, 122000, 152000, 190000),
            "staff": SalaryBand(135000, 170000, 218000, 278000),
            "principal": SalaryBand(188000, 238000, 305000, 395000),
        },
    },
}

# Currency symbols for display
CURRENCY_SYMBOLS = {
    "USD": "$",
    "GBP": "£",
    "EUR": "€",
    "INR": "₹",
    "CAD": "C$",
    "AUD": "A$",
}

# Region display names
REGION_NAMES = {
    "us": "United States",
    "uk": "United Kingdom",
    "germany": "Germany",
    "india": "India",
    "canada": "Canada",
    "australia": "Australia",
    "remote_global": "Remote (Global)",
}

# Map tier strings to salary level keys
TIER_TO_LEVEL = {
    "entry level": "entry",
    "entry": "entry",
    "junior": "junior",
    "strong junior": "junior",
    "mid-level": "mid",
    "mid level": "mid",
    "mid": "mid",
    "strong mid-level": "mid",
    "senior": "senior",
    "strong senior": "senior",
    "staff": "staff",
    "strong staff": "staff",
    "principal": "principal",
    "distinguished": "principal",
}


def get_available_regions() -> list[str]:
    """Get list of available regions"""
    return list(SALARY_DATA.keys())


def get_available_roles() -> list[str]:
    """Get list of available roles"""
    # All regions should have the same roles
    return list(SALARY_DATA["us"].keys())


def get_salary_band(
    region: str,
    role: str,
    level: str
) -> SalaryBand | None:
    """Get salary band for a specific region, role, and level"""
    region = region.lower().replace(" ", "_")
    role = role.lower().replace(" ", "_").replace("-", "_")
    level = level.lower()

    # Map common tier names to our level keys
    level = TIER_TO_LEVEL.get(level, level)

    if region not in SALARY_DATA:
        return None

    if role not in SALARY_DATA[region]:
        return None

    if level not in SALARY_DATA[region][role]:
        return None

    return SALARY_DATA[region][role][level]

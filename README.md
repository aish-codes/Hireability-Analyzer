---
title: Hireability Analyzer
emoji: 🎯
colorFrom: indigo
colorTo: purple
sdk: docker
app_port: 7860
pinned: false
license: mit
short_description: Score hireability from resume, GitHub & Kaggle
tags:
  - hiring
  - resume
  - github
  - kaggle
  - salary
  - career
---

# 🎯 Hireability Analyzer

**Analyze professional profiles and estimate hireability & market value in the AI era.**

[![Hugging Face Space](https://img.shields.io/badge/🤗%20Hugging%20Face-Space-blue)](https://huggingface.co/spaces/YOUR_USERNAME/hireability-analyzer)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

---

## 🚀 What It Does

This tool analyzes three key data sources to provide a comprehensive hireability assessment:

1. **📄 Resume** - Skills, experience, impact statements, education
2. **🐙 GitHub** - Repos, stars, activity, language diversity
3. **📊 Kaggle** - Tier, medals, competitions, notebooks

And outputs:

- **Hireability Score (0-100)** - Weighted composite score
- **Salary Estimate** - Regional salary ranges based on your profile
- **Category Breakdown** - See where you excel and where to improve
- **Recommendations** - Actionable steps to boost your profile

---

## 🧠 The Philosophy

In the age of AI coding assistants (Copilot, Claude Code, Cursor), traditional metrics like "years of experience" or "lines of code" are less meaningful. This tool evaluates:

| Old World | New World (What We Measure) |
|-----------|----------------------------|
| Years coding | Problem decomposition quality |
| Tech stack breadth | Depth in key areas |
| Code quantity | Project impact & documentation |
| Solo work | Collaboration signals |
| — | AI tool fluency |

---

## 📊 Scoring Categories

| Category | Weight | What We Look At |
|----------|--------|-----------------|
| Technical Skills | 20% | High-demand skills (PyTorch, LangChain, etc.) |
| Experience | 20% | Years + notable companies |
| GitHub Presence | 20% | Stars, repos, activity patterns |
| Kaggle Performance | 15% | Tier, medals, competitions |
| AI-Era Readiness | 10% | Modern tools, LLM experience |
| Communication | 10% | Impact statements, documentation |
| Notable Achievements | 5% | Big tech, high stars, awards |

Weights adjust based on target role (ML Engineer vs. SWE vs. Data Scientist).

---

## 💰 Salary Data

Regional salary estimates for:

- 🇺🇸 United States
- 🇬🇧 United Kingdom
- 🇩🇪 Germany
- 🇮🇳 India
- 🇨🇦 Canada
- 🇦🇺 Australia
- 🌍 Remote (Global)

Based on data from levels.fyi, Glassdoor, and industry surveys. Updated periodically.

---

## 🛠️ Local Development

### Prerequisites

- Python 3.10+
- pip

### Installation

```bash
# Clone the repo
git clone https://github.com/YOUR_USERNAME/hireability-analyzer.git
cd hireability-analyzer

# Install dependencies
pip install -r requirements.txt

# Run locally
python app.py
```

Visit `http://localhost:7860` in your browser.

### Environment Variables (Optional)

For higher API rate limits:

```bash
export GITHUB_TOKEN="your_github_personal_access_token"
export KAGGLE_USERNAME="your_kaggle_username"
export KAGGLE_KEY="your_kaggle_api_key"
```

---

## 🚀 Deploy to Hugging Face Spaces

1. Create a new Space at [huggingface.co/new-space](https://huggingface.co/new-space)
2. Select "Gradio" as the SDK
3. Upload all files from this repo
4. The Space will auto-build and deploy

### File Structure

```
hireability-analyzer/
├── app.py                 # Main Gradio interface
├── requirements.txt       # Dependencies
├── README.md              # This file
├── analyzers/
│   ├── __init__.py
│   ├── resume.py          # Resume parsing
│   ├── github.py          # GitHub API client
│   └── kaggle.py          # Kaggle API client
├── scoring/
│   ├── __init__.py
│   ├── engine.py          # Main scoring logic
│   └── weights.py         # Category weights
└── salary/
    ├── __init__.py
    ├── estimator.py       # Salary calculation
    └── regional_data.py   # Regional salary bands
```

---

## 🔧 Customization

### Adding New Regions

Edit `salary/regional_data.py`:

```python
SALARY_DATA["new_region"] = {
    "software_engineer": {
        "entry": SalaryBand(50000, 60000, 70000, 85000, "USD"),
        # ... other levels
    },
    # ... other roles
}
```

### Adjusting Weights

Edit `scoring/weights.py` to change how categories are weighted:

```python
ROLE_WEIGHTS["custom_role"] = CategoryWeights(
    technical_skills=0.25,
    experience=0.20,
    # ... etc
)
```

### Adding Skills

Edit the skill sets in `analyzers/resume.py`:

```python
TECH_SKILLS = {
    # Add new skills here
    "new_framework",
    "new_language",
}
```

---

## ⚠️ Limitations

1. **Resume Parsing** - PDFs with complex layouts may not parse perfectly
2. **GitHub API** - Rate limited without token (60 requests/hour)
3. **Kaggle Scraping** - May break if Kaggle changes their HTML
4. **Salary Data** - Estimates only; actual offers vary significantly
5. **Gaming** - Score can be gamed by optimizing for measured metrics

---

## 🔒 Privacy

- No data is stored permanently
- Resumes are processed in-memory and discarded
- GitHub/Kaggle data is fetched via public APIs
- No analytics or tracking

---

## 🤝 Contributing

Contributions welcome! Areas to improve:

- [ ] Better resume parsing (NER for job titles)
- [ ] LinkedIn integration
- [ ] More regions/roles
- [ ] Historical score tracking
- [ ] Interview question generation based on gaps

---

## 📜 License

MIT License - see [LICENSE](LICENSE) for details.

---

## 🙏 Acknowledgments

- [Gradio](https://gradio.app/) - Amazing ML demo framework
- [Hugging Face](https://huggingface.co/) - Free hosting for Spaces
- [levels.fyi](https://levels.fyi/) - Salary data inspiration
- The open source community 💜

---

**Built for the AI era. May your hireability score ever increase. 🚀**

"""
Hireability Analyzer - Hugging Face Space
Analyzes resumes, GitHub profiles, and Kaggle profiles to estimate hireability and salary
"""

import os
import sys
import tempfile
from pathlib import Path
from dotenv import load_dotenv

# Load .env file for secrets (HF_TOKEN, etc.)
load_dotenv()

# Add app directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import gradio as gr
import plotly.graph_objects as go
import plotly.express as px

# Import our modules
from analyzers import (
    analyze_resume,
    analyze_resume_text,
    analyze_github,
    analyze_kaggle,
    ResumeData,
    GitHubData,
    KaggleData,
)
from scoring import calculate_hireability, HireabilityResult
from salary import (
    estimate_salary,
    estimate_salary_all_regions,
    get_available_regions,
    get_available_roles,
    REGION_NAMES,
)
from risk_assessment import assess_risk, RiskResult
from leaderboard import submit_score, format_leaderboard_md


# ============================================================================
# CHART THEME  (dark-friendly — works on both dark and light backgrounds)
# ============================================================================

CHART_BG = "rgba(0,0,0,0)"
CHART_FONT = dict(family="Inter, system-ui, sans-serif", color="#e2e8f0")
CHART_GRID = "rgba(148,163,184,0.15)"
CHART_PALETTE = ["#818cf8", "#a78bfa", "#c084fc", "#e879f9", "#f472b6", "#fb7185", "#38bdf8"]


def _base_layout(**overrides):
    """Shared Plotly layout defaults."""
    defaults = dict(
        paper_bgcolor=CHART_BG,
        plot_bgcolor=CHART_BG,
        font=CHART_FONT,
        margin=dict(l=16, r=16, t=40, b=16),
    )
    defaults.update(overrides)
    return defaults


# ============================================================================
# VISUALIZATION FUNCTIONS
# ============================================================================

def create_score_gauge(score: float) -> go.Figure:
    """Minimal donut-style gauge."""
    if score < 40:
        color = "#ef4444"
    elif score < 60:
        color = "#f97316"
    elif score < 80:
        color = "#eab308"
    else:
        color = "#22c55e"

    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=score,
        number={"font": {"size": 52, "color": "#f1f5f9"}, "suffix": ""},
        gauge={
            "axis": {"range": [0, 100], "tickwidth": 0, "tickcolor": CHART_BG, "visible": False},
            "bar": {"color": color, "thickness": 0.82},
            "bgcolor": "rgba(51,65,85,0.6)",
            "borderwidth": 0,
            "steps": [],
            "shape": "angular",
        },
    ))
    fig.update_layout(**_base_layout(height=200, margin=dict(l=24, r=24, t=12, b=0)))
    return fig


def create_risk_gauge(risk_score: float) -> go.Figure:
    """Gauge for AI displacement risk (inverted colors — high = bad)."""
    if risk_score < 25:
        color = "#22c55e"
    elif risk_score < 45:
        color = "#eab308"
    elif risk_score < 65:
        color = "#f97316"
    else:
        color = "#ef4444"

    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=risk_score,
        number={"font": {"size": 44, "color": "#f1f5f9"}, "suffix": "%"},
        gauge={
            "axis": {"range": [0, 100], "tickwidth": 0, "tickcolor": CHART_BG, "visible": False},
            "bar": {"color": color, "thickness": 0.82},
            "bgcolor": "rgba(51,65,85,0.6)",
            "borderwidth": 0,
            "steps": [],
            "shape": "angular",
        },
    ))
    fig.update_layout(**_base_layout(height=190, margin=dict(l=24, r=24, t=12, b=0)))
    return fig


def create_category_radar(categories: list) -> go.Figure:
    """Spider / radar chart."""
    names = [cat.name for cat in categories]
    scores = [cat.score for cat in categories]
    names.append(names[0])
    scores.append(scores[0])

    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(
        r=scores, theta=names,
        fill="toself",
        fillcolor="rgba(129,140,248,0.18)",
        line=dict(color="#818cf8", width=2),
        marker=dict(size=5, color="#818cf8"),
    ))
    fig.update_layout(**_base_layout(
        height=340,
        polar=dict(
            bgcolor=CHART_BG,
            radialaxis=dict(visible=True, range=[0, 100], gridcolor=CHART_GRID,
                            tickfont=dict(size=10, color="#94a3b8")),
            angularaxis=dict(gridcolor=CHART_GRID,
                             tickfont=dict(size=11, color="#cbd5e1")),
        ),
        showlegend=False,
    ))
    return fig


def create_category_bars(categories: list) -> go.Figure:
    """Horizontal bar chart — sorted descending."""
    cats = sorted(categories, key=lambda c: c.score)
    names = [c.name for c in cats]
    scores = [c.score for c in cats]
    colors = [
        "#ef4444" if s < 40 else "#f97316" if s < 60 else "#eab308" if s < 80 else "#22c55e"
        for s in scores
    ]

    fig = go.Figure(go.Bar(
        x=scores, y=names, orientation="h",
        marker=dict(color=colors, cornerradius=4),
        text=[f"{s:.0f}" for s in scores],
        textposition="outside",
        textfont=dict(size=12, color="#e2e8f0"),
    ))
    fig.update_layout(**_base_layout(
        height=280,
        xaxis=dict(range=[0, 110], gridcolor=CHART_GRID, zeroline=False),
        yaxis=dict(automargin=True),
        margin=dict(l=8, r=24, t=8, b=8),
    ))
    return fig


def create_salary_comparison(salary_estimates: dict) -> go.Figure:
    """Grouped bar with error-bar ranges per region."""
    regions, mids, lows, highs, labels = [], [], [], [], []
    for _region, est in salary_estimates.items():
        regions.append(est.region_display)
        mids.append(est.mid)
        lows.append(est.low)
        highs.append(est.high)
        labels.append(f"{est.currency_symbol}{est.mid:,}")

    fig = go.Figure(go.Bar(
        x=regions, y=mids,
        error_y=dict(
            type="data", symmetric=False,
            array=[h - m for h, m in zip(highs, mids)],
            arrayminus=[m - l for l, m in zip(lows, mids)],
            color="#94a3b8", thickness=1.5,
        ),
        marker=dict(color="#818cf8", cornerradius=4),
        text=labels, textposition="outside",
        textfont=dict(size=11, color="#e2e8f0"),
    ))
    fig.update_layout(**_base_layout(
        height=340,
        yaxis=dict(gridcolor=CHART_GRID, zeroline=False),
        xaxis=dict(tickangle=-30),
        margin=dict(l=16, r=16, t=8, b=60),
    ))
    return fig


# ============================================================================
# MAIN ANALYSIS FUNCTION
# ============================================================================

def analyze_profile(
    resume_file,
    resume_text: str,
    github_username: str,
    kaggle_username: str,
    target_role: str,
    target_region: str,
    progress=gr.Progress(),
):
    results = {}

    # 1 — Resume
    progress(0.1, desc="Analyzing resume...")
    resume_data = ResumeData()
    if resume_file is not None:
        try:
            resume_data = analyze_resume(resume_file.name)
            results["resume_status"] = "Resume parsed successfully"
        except Exception as e:
            results["resume_status"] = f"Error parsing resume: {e}"
    elif resume_text and resume_text.strip():
        try:
            resume_data = analyze_resume_text(resume_text)
            results["resume_status"] = "Resume text analyzed"
        except Exception as e:
            results["resume_status"] = f"Error analyzing text: {e}"
    else:
        results["resume_status"] = None

    # 2 — GitHub
    progress(0.3, desc="Fetching GitHub profile...")
    github_data = GitHubData(profile_found=False)
    if github_username and github_username.strip():
        try:
            github_data = analyze_github(github_username.strip())
            if github_data.profile_found:
                results["github_status"] = f"{github_data.public_repos} repos | {github_data.total_stars} stars | {github_data.followers} followers"
            else:
                results["github_status"] = None
        except Exception as e:
            results["github_status"] = None
    else:
        results["github_status"] = None

    # 3 — Kaggle
    progress(0.5, desc="Fetching Kaggle profile...")
    kaggle_data = KaggleData(profile_found=False)
    if kaggle_username and kaggle_username.strip():
        try:
            kaggle_data = analyze_kaggle(kaggle_username.strip())
            if kaggle_data.profile_found:
                results["kaggle_status"] = f"{kaggle_data.tier.title()} | {kaggle_data.total_medals} medals | {kaggle_data.competitions_entered} competitions"
            else:
                results["kaggle_status"] = None
        except Exception as e:
            results["kaggle_status"] = None
    else:
        results["kaggle_status"] = None

    # 4 — Score
    progress(0.65, desc="Scoring...")
    role_key = target_role.lower().replace(" ", "_").replace("-", "_")
    hireability = calculate_hireability(resume=resume_data, github=github_data, kaggle=kaggle_data, role=role_key)

    # 5 — Salary
    progress(0.75, desc="Estimating salary...")
    region_mapping = {v.lower(): k for k, v in REGION_NAMES.items()}
    region_key = region_mapping.get(target_region.lower(), "us")
    primary_salary = estimate_salary(hireability, region=region_key, role=role_key)
    all_salaries = estimate_salary_all_regions(hireability, role=role_key)

    # 6 — AI Risk Assessment
    progress(0.85, desc="Assessing AI risk...")
    risk_result = assess_risk(hireability, role=role_key)

    # 7 — Charts
    progress(0.95, desc="Rendering...")
    gauge_fig = create_score_gauge(hireability.total_score)
    radar_fig = create_category_radar(hireability.categories)
    bars_fig = create_category_bars(hireability.categories)
    salary_fig = create_salary_comparison(all_salaries) if all_salaries else None
    risk_gauge_fig = create_risk_gauge(risk_result.risk_score)

    # 8 — Build markdown outputs

    # --- sources pill row ---
    src_parts = []
    if results.get("resume_status"):
        src_parts.append(f"**Resume** -- {results['resume_status']}")
    if results.get("github_status"):
        src_parts.append(f"**GitHub** -- {results['github_status']}")
    if results.get("kaggle_status"):
        src_parts.append(f"**Kaggle** -- {results['kaggle_status']}")
    sources_md = " | ".join(src_parts) if src_parts else "*No data sources connected.*"

    # --- hero card ---
    hero_md = '<div style="text-align:center;padding:4px 0 0"><span style="font-size:13px;color:#64748b;text-transform:uppercase;letter-spacing:1.5px">Hireability Score</span></div>'

    # --- tier / meta strip ---
    conf_pct = int(hireability.confidence * 100)
    meta_md = f"""| | |
|:--|--:|
| **Tier** | {hireability.tier} |
| **Confidence** | {conf_pct}% |
| **Role** | {target_role} |
| **Region** | {target_region} |"""

    # --- salary card ---
    if primary_salary:
        salary_md = f"""**{primary_salary.formatted_range}** {primary_salary.currency}
| | |
|:--|--:|
| **Midpoint** | {primary_salary.formatted_mid} |
| **Level** | {primary_salary.level} |
| **Percentile** | {primary_salary.percentile_low}th - {primary_salary.percentile_high}th |"""
    else:
        salary_md = "*Salary data unavailable for this combination.*"

    # --- strengths / improvements ---
    if hireability.strengths:
        strengths_md = "\n".join(f"- {s}" for s in hireability.strengths)
    else:
        strengths_md = "*Add more data to surface strengths.*"

    if hireability.areas_for_improvement:
        improve_md = "\n".join(f"- {s}" for s in hireability.areas_for_improvement)
    else:
        improve_md = "*Looking good -- keep building your profile.*"

    # --- detailed breakdown ---
    detail_rows = []
    for cat in sorted(hireability.categories, key=lambda c: c.score, reverse=True):
        bar_len = int(cat.score / 5)
        bar = "█" * bar_len + "░" * (20 - bar_len)
        detail_rows.append(f"**{cat.name}** -- {cat.score:.0f}/100  x{cat.weight*100:.0f}%\n`{bar}`")
        if cat.recommendations:
            for rec in cat.recommendations[:1]:
                detail_rows.append(f"  -> _{rec}_")
    details_md = "\n\n".join(detail_rows)

    # --- AI risk card ---
    risk_header_md = f'<div style="text-align:center;padding:4px 0 0"><span style="font-size:13px;color:#64748b;text-transform:uppercase;letter-spacing:1.5px">AI Displacement Risk</span></div>'

    risk_meta_md = f"""| | |
|:--|--:|
| **Risk Level** | {risk_result.risk_label} |
| **Timeline** | ~{risk_result.timeline_years} years |
| **Role** | {target_role} |"""

    risk_desc_md = risk_result.role_profile.description

    # At-risk tasks
    at_risk_md = "\n".join(f"- {t}" for t in risk_result.most_at_risk_tasks)

    # Resilient tasks
    resilient_md = "\n".join(f"- {t}" for t in risk_result.resilient_tasks)

    # Risk tips
    if risk_result.personalized_tips:
        tips_md = "\n".join(f"- {t}" for t in risk_result.personalized_tips)
    else:
        tips_md = "*Your profile looks well-positioned against AI disruption.*"

    # Risk modifiers
    if risk_result.modifiers_applied:
        mods_md = "\n".join(f"- {m}" for m in risk_result.modifiers_applied)
    else:
        mods_md = "*No specific modifiers applied.*"

    return (
        sources_md,
        hero_md,
        meta_md,
        salary_md,
        strengths_md,
        improve_md,
        details_md,
        gauge_fig,
        radar_fig,
        bars_fig,
        salary_fig,
        # Risk outputs
        risk_header_md,
        risk_gauge_fig,
        risk_meta_md,
        risk_desc_md,
        at_risk_md,
        resilient_md,
        tips_md,
        mods_md,
    )


# ============================================================================
# CHATBOT
# ============================================================================

# Store last analysis result for chatbot context
_last_analysis = {}


def _build_chatbot_context() -> str:
    """Build a context string from the most recent analysis for the chatbot."""
    ctx = _last_analysis
    if not ctx:
        return "No analysis has been run yet."

    parts = ["Based on the user's most recent analysis:"]
    if ctx.get("hireability"):
        h = ctx["hireability"]
        parts.append(f"- Hireability score: {h.total_score}/100 (Tier: {h.tier})")
        parts.append(f"- Confidence: {h.confidence*100:.0f}%")
        if h.strengths:
            parts.append(f"- Strengths: {', '.join(h.strengths)}")
        if h.areas_for_improvement:
            parts.append(f"- Areas to improve: {', '.join(h.areas_for_improvement)}")
        for cat in h.categories:
            parts.append(f"- {cat.name}: {cat.score:.0f}/100 (weight {cat.weight*100:.0f}%)")
            if cat.recommendations:
                parts.append(f"  Recommendations: {'; '.join(cat.recommendations)}")
    if ctx.get("risk"):
        r = ctx["risk"]
        parts.append(f"- AI displacement risk: {r.risk_score}% ({r.risk_label})")
        parts.append(f"- Estimated timeline: ~{r.timeline_years} years")
        if r.personalized_tips:
            parts.append(f"- Risk reduction tips: {'; '.join(r.personalized_tips)}")
    if ctx.get("salary"):
        s = ctx["salary"]
        parts.append(f"- Salary estimate: {s.formatted_range} {s.currency} ({s.level} level)")
    if ctx.get("role"):
        parts.append(f"- Target role: {ctx['role']}")
    if ctx.get("region"):
        parts.append(f"- Target region: {ctx['region']}")
    return "\n".join(parts)


SYSTEM_PROMPT = """You are a career advisor AI assistant integrated into the Hireability Analyzer tool.
Your job is to help users improve their resume, GitHub profile, Kaggle profile, and overall hireability.

You have access to the user's analysis results (provided as context below). Use these to give specific,
actionable advice. Be encouraging but honest.

Guidelines:
- Give concrete, specific advice (not vague platitudes)
- Reference the user's actual scores and data when available
- Suggest specific skills, projects, or actions they can take
- When discussing salary, mention that estimates are approximate
- If asked about AI risk, reference their specific risk factors
- Keep responses concise and well-structured with bullet points
- If no analysis has been run yet, encourage the user to run one first
- You can help with: resume tips, GitHub advice, Kaggle strategy, salary insights, AI risk, skills to learn, career advice

Do NOT make up data. Only reference scores and details that appear in the context provided."""

# Groq model for the chatbot
GROQ_MODEL = os.environ.get("GROQ_CHAT_MODEL", "llama-3.1-8b-instant")


def _call_groq_model(messages: list[dict]) -> str:
    """Call the Groq API for chat completions."""
    from groq import Groq

    client = Groq(api_key=os.environ.get("GROQ_API_KEY"))
    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=messages,
        max_tokens=1024,
        temperature=0.7,
    )
    return response.choices[0].message.content


def chatbot_respond(message: str, history: list):
    """Generate a response using Groq LLM with analysis context."""
    context = _build_chatbot_context()

    system_with_context = f"{SYSTEM_PROMPT}\n\n--- USER ANALYSIS CONTEXT ---\n{context}\n--- END CONTEXT ---"

    messages = [{"role": "system", "content": system_with_context}]

    for msg in (history or []):
        if msg.get("role") in ("user", "assistant"):
            messages.append({"role": msg["role"], "content": msg["content"]})

    messages.append({"role": "user", "content": message})

    try:
        return _call_groq_model(messages)
    except Exception as e:
        return f"Sorry, I couldn't connect to the AI model. Error: {e}\n\nPlease make sure the `GROQ_API_KEY` environment variable is set."


# Wrapper that stores analysis context before returning
def analyze_and_store(
    resume_file, resume_text, github_username, kaggle_username,
    target_role, target_region, progress=gr.Progress(),
):
    """Run analysis and store results for chatbot context."""
    result = analyze_profile(
        resume_file, resume_text, github_username, kaggle_username,
        target_role, target_region, progress,
    )

    # Re-derive hireability and risk for chatbot context
    # (cheaper to re-derive than to thread through 19 outputs)
    resume_data = ResumeData()
    if resume_file is not None:
        try:
            resume_data = analyze_resume(resume_file.name)
        except Exception:
            pass
    elif resume_text and resume_text.strip():
        try:
            resume_data = analyze_resume_text(resume_text)
        except Exception:
            pass

    github_data = GitHubData(profile_found=False)
    if github_username and github_username.strip():
        try:
            github_data = analyze_github(github_username.strip())
        except Exception:
            pass

    kaggle_data = KaggleData(profile_found=False)
    if kaggle_username and kaggle_username.strip():
        try:
            kaggle_data = analyze_kaggle(kaggle_username.strip())
        except Exception:
            pass

    role_key = target_role.lower().replace(" ", "_").replace("-", "_")
    hireability = calculate_hireability(resume=resume_data, github=github_data, kaggle=kaggle_data, role=role_key)
    region_mapping = {v.lower(): k for k, v in REGION_NAMES.items()}
    region_key = region_mapping.get(target_region.lower(), "us")
    primary_salary = estimate_salary(hireability, region=region_key, role=role_key)
    risk_result = assess_risk(hireability, role=role_key)

    _last_analysis.update({
        "hireability": hireability,
        "risk": risk_result,
        "salary": primary_salary,
        "role": target_role,
        "region": target_region,
    })

    return result


# ============================================================================
# GRADIO INTERFACE
# ============================================================================

ROLE_OPTIONS = [
    "Software Engineer", "ML Engineer", "Data Scientist", "AI Engineer",
    "Product Manager", "Data Analyst", "DevOps Engineer",
    "Frontend Developer", "Backend Developer", "Full Stack Developer",
    "UX Designer", "Cybersecurity Analyst", "Cloud Architect", "QA Engineer",
]
REGION_OPTIONS = list(REGION_NAMES.values())

CUSTOM_CSS = """
/* ---- layout ---- */
.gradio-container { max-width: 1100px !important; }

/* ---- Compact prose ---- */
.prose h1, .prose h2, .prose h3 { margin-top: 0.4em !important; margin-bottom: 0.2em !important; }
.prose p, .prose ul, .prose li { margin-top: 0.15em !important; margin-bottom: 0.15em !important; }
.prose table { margin: 0.3em 0 !important; font-size: 0.92em; }
.prose table td, .prose table th { padding: 4px 10px !important; }

/* ---- compact inputs ---- */
.compact-input textarea, .compact-input input { padding: 6px 10px !important; font-size: 0.92em !important; }

/* ---- hero score area ---- */
.score-hero { border-radius: 14px; padding: 0 !important; }

/* ---- analysis button ---- */
.analyze-btn { min-height: 44px !important; font-size: 1em !important; border-radius: 10px !important; }

/* ============================================
   Floating chatbot overlay (bottom-right)
   ============================================ */
#chatbot-floating-wrapper {
    position: fixed !important;
    bottom: 24px;
    right: 24px;
    z-index: 9999;
    width: auto !important;
    max-width: none !important;
    min-width: 0 !important;
    padding: 0 !important;
    margin: 0 !important;
    background: none !important;
    border: none !important;
    box-shadow: none !important;
    display: flex;
    flex-direction: column;
    align-items: flex-end;
    gap: 10px;
    pointer-events: none;
}
#chatbot-floating-wrapper > * {
    pointer-events: auto;
}

/* Toggle button */
#chatbot-toggle-btn {
    width: 56px !important;
    height: 56px !important;
    min-width: 56px !important;
    border-radius: 50% !important;
    font-size: 24px !important;
    padding: 0 !important;
    background: #6366f1 !important;
    color: white !important;
    border: none !important;
    box-shadow: 0 4px 20px rgba(99,102,241,0.4) !important;
    cursor: pointer;
    display: flex !important;
    align-items: center;
    justify-content: center;
    order: 2;
}
#chatbot-toggle-btn:hover {
    background: #4f46e5 !important;
    box-shadow: 0 6px 24px rgba(99,102,241,0.55) !important;
}

/* Chat panel */
#chatbot-panel {
    display: none;
    flex-direction: column;
    width: 380px !important;
    max-height: 520px;
    background: #1e293b !important;
    border: 1px solid rgba(148,163,184,0.25) !important;
    border-radius: 16px !important;
    box-shadow: 0 8px 40px rgba(0,0,0,0.45) !important;
    overflow: hidden;
    order: 1;
    padding: 0 !important;
}

/* Panel header */
#chatbot-panel-header {
    padding: 14px 18px !important;
    margin: 0 !important;
    background: #334155 !important;
    border-bottom: 1px solid rgba(148,163,184,0.15);
    border-radius: 16px 16px 0 0 !important;
}
#chatbot-panel-header h4 {
    margin: 0 !important;
    font-size: 0.95em !important;
    color: #f1f5f9 !important;
}

/* Chat messages area */
#chatbot-messages {
    border: none !important;
    background: #0f172a !important;
    border-radius: 0 !important;
}

/* Chat input */
#chatbot-input {
    border-top: 1px solid rgba(148,163,184,0.15) !important;
    border-radius: 0 0 16px 16px !important;
}
#chatbot-input textarea {
    padding: 10px 14px !important;
    font-size: 0.9em !important;
    background: #1e293b !important;
    color: #e2e8f0 !important;
    border: none !important;
    border-radius: 0 0 16px 16px !important;
}

/* Remove extra Gradio wrapper styling on the floating container */
#chatbot-floating-wrapper .block {
    background: none !important;
    border: none !important;
    box-shadow: none !important;
    padding: 0 !important;
}
"""

THEME = gr.themes.Default(
    primary_hue=gr.themes.colors.indigo,
    secondary_hue=gr.themes.colors.slate,
    neutral_hue=gr.themes.colors.slate,
    font=gr.themes.GoogleFont("Inter"),
)
# Force dark mode colors
THEME.set(
    body_background_fill="#0f172a",
    body_background_fill_dark="#0f172a",
    body_text_color="#e2e8f0",
    body_text_color_dark="#e2e8f0",
    body_text_color_subdued="#94a3b8",
    body_text_color_subdued_dark="#94a3b8",
    background_fill_primary="#1e293b",
    background_fill_primary_dark="#1e293b",
    background_fill_secondary="#1e293b",
    background_fill_secondary_dark="#1e293b",
    block_background_fill="#1e293b",
    block_background_fill_dark="#1e293b",
    block_border_color="rgba(148,163,184,0.2)",
    block_border_color_dark="rgba(148,163,184,0.2)",
    block_label_background_fill="#1e293b",
    block_label_background_fill_dark="#1e293b",
    block_label_text_color="#cbd5e1",
    block_label_text_color_dark="#cbd5e1",
    block_title_text_color="#f1f5f9",
    block_title_text_color_dark="#f1f5f9",
    input_background_fill="#0f172a",
    input_background_fill_dark="#0f172a",
    input_border_color="rgba(148,163,184,0.25)",
    input_border_color_dark="rgba(148,163,184,0.25)",
    input_placeholder_color="#64748b",
    input_placeholder_color_dark="#64748b",
    panel_background_fill="#1e293b",
    panel_background_fill_dark="#1e293b",
    panel_border_color="rgba(148,163,184,0.2)",
    panel_border_color_dark="rgba(148,163,184,0.2)",
    border_color_primary="rgba(148,163,184,0.2)",
    border_color_primary_dark="rgba(148,163,184,0.2)",
    shadow_spread="none",
    shadow_spread_dark="none",
    block_shadow="none",
    block_shadow_dark="none",
    table_text_color="#e2e8f0",
    table_text_color_dark="#e2e8f0",
    table_border_color="rgba(148,163,184,0.15)",
    table_border_color_dark="rgba(148,163,184,0.15)",
    table_even_background_fill="rgba(30,41,59,0.5)",
    table_even_background_fill_dark="rgba(30,41,59,0.5)",
    table_odd_background_fill="#1e293b",
    table_odd_background_fill_dark="#1e293b",
    checkbox_background_color="#0f172a",
    checkbox_background_color_dark="#0f172a",
    checkbox_border_color="rgba(148,163,184,0.3)",
    checkbox_border_color_dark="rgba(148,163,184,0.3)",
    checkbox_label_background_fill="#1e293b",
    checkbox_label_background_fill_dark="#1e293b",
    checkbox_label_text_color="#e2e8f0",
    checkbox_label_text_color_dark="#e2e8f0",
    accordion_text_color="#e2e8f0",
    accordion_text_color_dark="#e2e8f0",
)

with gr.Blocks(title="Hireability Analyzer") as demo:

    # ---- Header ----
    gr.Markdown("# Hireability Analyzer\nUpload a resume and connect GitHub / Kaggle to get a hireability score, salary estimates, and AI risk assessment.")

    # ---- Input row ----
    with gr.Row(equal_height=True):
        with gr.Column(scale=1, min_width=260):
            gr.Markdown("#### Resume")
            resume_file = gr.File(label="Upload PDF / DOCX", file_types=[".pdf", ".docx", ".doc", ".txt"], height=80)
            resume_text = gr.Textbox(label="Or paste text", lines=3, elem_classes=["compact-input"])

        with gr.Column(scale=1, min_width=220):
            gr.Markdown("#### Profiles")
            github_input = gr.Textbox(label="GitHub username", placeholder="e.g. torvalds", elem_classes=["compact-input"])
            kaggle_input = gr.Textbox(label="Kaggle username", placeholder="e.g. kaggle-user", elem_classes=["compact-input"])

        with gr.Column(scale=1, min_width=200):
            gr.Markdown("#### Target")
            role_dropdown = gr.Dropdown(choices=ROLE_OPTIONS, value="Software Engineer", label="Role")
            region_dropdown = gr.Dropdown(choices=REGION_OPTIONS, value="United States", label="Region")
            analyze_btn = gr.Button("Analyze", variant="primary", elem_classes=["analyze-btn"])

    # ---- Data-source status (single line) ----
    sources_output = gr.Markdown()

    # ---- Results row: gauge + meta + salary ----
    with gr.Row(equal_height=True):
        with gr.Column(scale=1, min_width=200):
            hero_output = gr.Markdown(elem_classes=["score-hero"])
            gauge_plot = gr.Plot(show_label=False)
        with gr.Column(scale=1, min_width=200):
            gr.Markdown("#### Profile")
            meta_output = gr.Markdown()
        with gr.Column(scale=1, min_width=200):
            gr.Markdown("#### Salary Estimate")
            salary_output = gr.Markdown()

    # ---- Tabbed detail sections ----
    with gr.Tabs():
        with gr.TabItem("Category Breakdown"):
            with gr.Row():
                with gr.Column(scale=1):
                    radar_plot = gr.Plot(show_label=False)
                with gr.Column(scale=1):
                    bars_plot = gr.Plot(show_label=False)

        with gr.TabItem("Salary by Region"):
            salary_plot = gr.Plot(show_label=False)

        with gr.TabItem("AI Displacement Risk"):
            with gr.Row(equal_height=True):
                with gr.Column(scale=1, min_width=200):
                    risk_header_output = gr.Markdown(elem_classes=["score-hero"])
                    risk_gauge_plot = gr.Plot(show_label=False)
                    risk_meta_output = gr.Markdown()
                with gr.Column(scale=2, min_width=300):
                    risk_desc_output = gr.Markdown()
                    gr.Markdown("#### Personalized Risk Reduction Tips")
                    risk_tips_output = gr.Markdown()

            with gr.Row():
                with gr.Column(scale=1):
                    gr.Markdown("#### Tasks Most at Risk")
                    risk_atrisk_output = gr.Markdown()
                with gr.Column(scale=1):
                    gr.Markdown("#### Resilient Tasks")
                    risk_resilient_output = gr.Markdown()

            with gr.Accordion("Risk Score Modifiers (how your score was calculated)", open=False):
                risk_mods_output = gr.Markdown()

        with gr.TabItem("Strengths & Improvements"):
            with gr.Row():
                with gr.Column(scale=1):
                    gr.Markdown("#### Strengths")
                    strengths_output = gr.Markdown()
                with gr.Column(scale=1):
                    gr.Markdown("#### Areas for Improvement")
                    improve_output = gr.Markdown()

        with gr.TabItem("Detailed Scores"):
            details_output = gr.Markdown()

        with gr.TabItem("Leaderboard"):
            gr.Markdown("#### Top 20 Hireability Scores\nRun an analysis, then submit your score to compete!")
            leaderboard_output = gr.Markdown(value=format_leaderboard_md())
            with gr.Row():
                lb_name_input = gr.Textbox(
                    label="Display Name",
                    placeholder="Enter your name to submit",
                    scale=2,
                    elem_classes=["compact-input"],
                )
                lb_submit_btn = gr.Button("Submit My Score", variant="primary", scale=1)
            lb_status_output = gr.Markdown()

    # ---- Footer ----
    gr.Markdown(
        "<center style='color:#64748b;font-size:0.82em;padding:12px 0'>"
        "Estimates only -- actual salaries vary by company, negotiation & other factors. "
        "No data is stored. "
        "Built with Gradio.</center>"
    )

    # ---- Floating Chatbot (bottom-right overlay) ----
    with gr.Column(elem_id="chatbot-floating-wrapper", visible=True):
        # Toggle button (always visible)
        chat_toggle = gr.Button(
            "💬",
            elem_id="chatbot-toggle-btn",
            size="sm",
        )
        # Chat panel (shown/hidden via JS)
        with gr.Column(elem_id="chatbot-panel"):
            gr.Markdown("#### Career Advisor", elem_id="chatbot-panel-header")
            chatbot = gr.Chatbot(
                height=340,
                placeholder="Run an analysis, then ask me for advice...",
                elem_id="chatbot-messages",
            )
            chat_input = gr.Textbox(
                placeholder="Ask about resume, skills, salary, AI risk...",
                show_label=False,
                elem_id="chatbot-input",
            )

    # ---- Wiring ----
    all_outputs = [
        sources_output, hero_output, meta_output, salary_output,
        strengths_output, improve_output, details_output,
        gauge_plot, radar_plot, bars_plot, salary_plot,
        # Risk outputs
        risk_header_output, risk_gauge_plot, risk_meta_output,
        risk_desc_output, risk_atrisk_output, risk_resilient_output,
        risk_tips_output, risk_mods_output,
    ]

    analyze_btn.click(
        fn=analyze_and_store,
        inputs=[resume_file, resume_text, github_input, kaggle_input, role_dropdown, region_dropdown],
        outputs=all_outputs,
    )

    # ---- Chatbot wiring ----
    def user_message(message, history):
        """Append user message and generate bot response."""
        history = history or []
        if not message.strip():
            return "", history
        history.append({"role": "user", "content": message})
        response = chatbot_respond(message, history)
        history.append({"role": "assistant", "content": response})
        return "", history

    chat_input.submit(
        fn=user_message,
        inputs=[chat_input, chatbot],
        outputs=[chat_input, chatbot],
    )

    # ---- Leaderboard wiring ----
    def submit_to_leaderboard(name):
        ctx = _last_analysis
        if not ctx.get("hireability"):
            return "*Run an analysis first before submitting.*", format_leaderboard_md()
        h = ctx["hireability"]
        role = ctx.get("role", "Software Engineer")
        success, msg = submit_score(name, h.total_score, h.tier, role)
        return f"**{msg}**", format_leaderboard_md()

    lb_submit_btn.click(
        fn=submit_to_leaderboard,
        inputs=[lb_name_input],
        outputs=[lb_status_output, leaderboard_output],
    )

    # JS to toggle the chatbot panel open/closed
    chat_toggle.click(fn=None, js="""
    () => {
        const panel = document.getElementById('chatbot-panel');
        const btn = document.getElementById('chatbot-toggle-btn');
        if (!panel) return;
        const isOpen = panel.style.display !== 'none';
        panel.style.display = isOpen ? 'none' : 'flex';
        btn.textContent = isOpen ? '💬' : '✕';
    }
    """)


if __name__ == "__main__":
    demo.launch(server_name="0.0.0.0", server_port=7860, share=False, css=CUSTOM_CSS, theme=THEME)

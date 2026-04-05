"""
Hireability Analyzer - Hugging Face Space
Analyzes resumes, GitHub profiles, and Kaggle profiles to estimate hireability and salary
"""

import os
import sys
import tempfile
from pathlib import Path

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


# ============================================================================
# CHART THEME
# ============================================================================

CHART_BG = "rgba(0,0,0,0)"
CHART_FONT = dict(family="Inter, system-ui, sans-serif", color="#e2e8f0")
CHART_GRID = "rgba(148,163,184,0.12)"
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
        color = "#f87171"
    elif score < 60:
        color = "#fb923c"
    elif score < 80:
        color = "#facc15"
    else:
        color = "#4ade80"

    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=score,
        number={"font": {"size": 52, "color": "#f1f5f9"}, "suffix": ""},
        gauge={
            "axis": {"range": [0, 100], "tickwidth": 0, "tickcolor": CHART_BG, "visible": False},
            "bar": {"color": color, "thickness": 0.82},
            "bgcolor": "rgba(51,65,85,0.45)",
            "borderwidth": 0,
            "steps": [],
            "shape": "angular",
        },
    ))
    fig.update_layout(**_base_layout(height=200, margin=dict(l=24, r=24, t=12, b=0)))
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
            radialaxis=dict(visible=True, range=[0, 100], gridcolor=CHART_GRID, tickfont=dict(size=10, color="#94a3b8")),
            angularaxis=dict(gridcolor=CHART_GRID, tickfont=dict(size=11, color="#cbd5e1")),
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
        "#f87171" if s < 40 else "#fb923c" if s < 60 else "#facc15" if s < 80 else "#4ade80"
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
    progress(0.1, desc="Analyzing resume…")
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
    progress(0.3, desc="Fetching GitHub profile…")
    github_data = GitHubData(profile_found=False)
    if github_username and github_username.strip():
        try:
            github_data = analyze_github(github_username.strip())
            if github_data.profile_found:
                results["github_status"] = f"{github_data.public_repos} repos · {github_data.total_stars} stars · {github_data.followers} followers"
            else:
                results["github_status"] = None
        except Exception as e:
            results["github_status"] = None
    else:
        results["github_status"] = None

    # 3 — Kaggle
    progress(0.5, desc="Fetching Kaggle profile…")
    kaggle_data = KaggleData(profile_found=False)
    if kaggle_username and kaggle_username.strip():
        try:
            kaggle_data = analyze_kaggle(kaggle_username.strip())
            if kaggle_data.profile_found:
                results["kaggle_status"] = f"{kaggle_data.tier.title()} · {kaggle_data.total_medals} medals · {kaggle_data.competitions_entered} competitions"
            else:
                results["kaggle_status"] = None
        except Exception as e:
            results["kaggle_status"] = None
    else:
        results["kaggle_status"] = None

    # 4 — Score
    progress(0.7, desc="Scoring…")
    role_key = target_role.lower().replace(" ", "_").replace("-", "_")
    hireability = calculate_hireability(resume=resume_data, github=github_data, kaggle=kaggle_data, role=role_key)

    # 5 — Salary
    progress(0.85, desc="Estimating salary…")
    region_mapping = {v.lower(): k for k, v in REGION_NAMES.items()}
    region_key = region_mapping.get(target_region.lower(), "us")
    primary_salary = estimate_salary(hireability, region=region_key, role=role_key)
    all_salaries = estimate_salary_all_regions(hireability, role=role_key)

    # 6 — Charts
    progress(0.95, desc="Rendering…")
    gauge_fig = create_score_gauge(hireability.total_score)
    radar_fig = create_category_radar(hireability.categories)
    bars_fig = create_category_bars(hireability.categories)
    salary_fig = create_salary_comparison(all_salaries) if all_salaries else None

    # 7 — Build markdown outputs

    # --- sources pill row ---
    src_parts = []
    if results.get("resume_status"):
        src_parts.append(f"**Resume** — {results['resume_status']}")
    if results.get("github_status"):
        src_parts.append(f"**GitHub** — {results['github_status']}")
    if results.get("kaggle_status"):
        src_parts.append(f"**Kaggle** — {results['kaggle_status']}")
    sources_md = " &nbsp;|&nbsp; ".join(src_parts) if src_parts else "*No data sources connected.*"

    # --- hero card ---
    conf_pct = int(hireability.confidence * 100)
    hero_md = f"""<div style="text-align:center;padding:4px 0 0">
<span style="font-size:13px;color:#94a3b8;text-transform:uppercase;letter-spacing:1.5px">Hireability Score</span>
</div>"""

    # --- tier / meta strip ---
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
| **Percentile** | {primary_salary.percentile_low}th – {primary_salary.percentile_high}th |"""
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
        improve_md = "*Looking good — keep building your profile.*"

    # --- detailed breakdown ---
    detail_rows = []
    for cat in sorted(hireability.categories, key=lambda c: c.score, reverse=True):
        bar_len = int(cat.score / 5)
        bar = "█" * bar_len + "░" * (20 - bar_len)
        detail_rows.append(f"**{cat.name}** — {cat.score:.0f}/100 &nbsp;×{cat.weight*100:.0f}%\n`{bar}`")
        if cat.recommendations:
            for rec in cat.recommendations[:1]:
                detail_rows.append(f"  ↳ _{rec}_")
    details_md = "\n\n".join(detail_rows)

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
    )


# ============================================================================
# GRADIO INTERFACE
# ============================================================================

ROLE_OPTIONS = ["Software Engineer", "ML Engineer", "Data Scientist", "AI Engineer"]
REGION_OPTIONS = list(REGION_NAMES.values())

CUSTOM_CSS = """
/* ---- root overrides ---- */
.gradio-container { max-width: 1060px !important; }
.prose h1, .prose h2, .prose h3 { margin-top: 0.4em !important; margin-bottom: 0.2em !important; }
.prose p, .prose ul, .prose li { margin-top: 0.15em !important; margin-bottom: 0.15em !important; }
.prose table { margin: 0.3em 0 !important; font-size: 0.92em; }
.prose table td, .prose table th { padding: 2px 8px !important; }

/* compact inputs */
.compact-input textarea, .compact-input input { padding: 6px 10px !important; font-size: 0.92em !important; }

/* hero score area */
.score-hero { border-radius: 14px; padding: 0 !important; }

/* card helper */
.card-section { border: 1px solid rgba(148,163,184,0.15); border-radius: 12px; padding: 14px 18px !important; }

/* analysis button */
.analyze-btn { min-height: 44px !important; font-size: 1em !important; border-radius: 10px !important; }

/* tab labels */
.tabs .tab-nav button { font-size: 0.88em !important; padding: 6px 14px !important; }
"""

with gr.Blocks(title="Hireability Analyzer", css=CUSTOM_CSS, theme=gr.themes.Base(
    primary_hue=gr.themes.colors.indigo,
    secondary_hue=gr.themes.colors.slate,
    neutral_hue=gr.themes.colors.slate,
    font=gr.themes.GoogleFont("Inter"),
)) as demo:

    # ---- Header ----
    gr.Markdown("# Hireability Analyzer\nUpload a resume and connect GitHub / Kaggle to get a hireability score with salary estimates.")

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

    # ---- Footer ----
    gr.Markdown(
        "<center style='color:#64748b;font-size:0.82em;padding:12px 0'>"
        "Estimates only — actual salaries vary by company, negotiation & other factors. "
        "No data is stored. "
        "Built with Gradio.</center>"
    )

    # ---- Wiring ----
    analyze_btn.click(
        fn=analyze_profile,
        inputs=[resume_file, resume_text, github_input, kaggle_input, role_dropdown, region_dropdown],
        outputs=[sources_output, hero_output, meta_output, salary_output, strengths_output, improve_output, details_output, gauge_plot, radar_plot, bars_plot, salary_plot],
    )


if __name__ == "__main__":
    demo.launch(server_name="0.0.0.0", server_port=7860, share=False)
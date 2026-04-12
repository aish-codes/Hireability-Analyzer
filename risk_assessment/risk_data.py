"""
AI Job Displacement Risk Data
Estimates how likely different job roles and skill profiles
are to be significantly impacted by AI automation.

Sources (conceptual):
- McKinsey Global Institute reports on automation
- World Economic Forum Future of Jobs reports
- Stanford HAI AI Index
- OpenAI/UPenn research on LLM labor market impact
"""

from dataclasses import dataclass


@dataclass
class RoleRiskProfile:
    """Risk profile for a specific job role."""
    base_risk: float          # 0-100 base automation risk
    timeline_years: int       # Estimated years before significant impact
    risk_label: str           # "Low", "Moderate", "High", "Very High"
    description: str          # Human-readable summary
    most_at_risk: list[str]   # Sub-tasks most likely automated
    resilient_aspects: list[str]  # Sub-tasks likely to remain human


ROLE_RISK_PROFILES = {
    "software_engineer": RoleRiskProfile(
        base_risk=38,
        timeline_years=8,
        risk_label="Moderate",
        description=(
            "AI coding assistants are rapidly improving at routine code generation, "
            "bug fixes, and boilerplate. However, system design, architecture decisions, "
            "and cross-team coordination remain deeply human. Engineers who adapt to "
            "AI-augmented workflows will likely see productivity gains rather than displacement."
        ),
        most_at_risk=[
            "Boilerplate and CRUD code generation",
            "Simple bug fixes and code reviews",
            "Writing unit tests for straightforward logic",
            "Documentation generation",
            "Dependency updates and migrations",
        ],
        resilient_aspects=[
            "System architecture and design trade-offs",
            "Cross-team technical leadership",
            "Debugging complex distributed systems",
            "Security and reliability engineering",
            "Product-engineering collaboration",
        ],
    ),
    "ml_engineer": RoleRiskProfile(
        base_risk=30,
        timeline_years=10,
        risk_label="Low-Moderate",
        description=(
            "ML Engineers build the infrastructure that powers AI itself. While AutoML "
            "and foundation models reduce the need for custom model training, the demand "
            "for deploying, monitoring, and scaling ML systems continues to grow. "
            "This role is more likely to evolve than disappear."
        ),
        most_at_risk=[
            "Hyperparameter tuning and basic model selection",
            "Standard data pipeline construction",
            "Routine model retraining and versioning",
            "Feature engineering for tabular data",
        ],
        resilient_aspects=[
            "ML system design and MLOps architecture",
            "Model reliability, monitoring, and incident response",
            "Custom model development for novel domains",
            "Optimizing inference at scale (cost, latency)",
            "Bridging research and production",
        ],
    ),
    "data_scientist": RoleRiskProfile(
        base_risk=52,
        timeline_years=5,
        risk_label="Moderate-High",
        description=(
            "LLMs and AI analytics tools are automating many traditional data science "
            "tasks: EDA, visualization, basic modeling, and report generation. "
            "Data scientists who focus purely on SQL + sklearn are most exposed. "
            "Those who move toward causal inference, experiment design, or domain-specific "
            "modeling retain strong positioning."
        ),
        most_at_risk=[
            "Exploratory data analysis and visualization",
            "Standard predictive modeling (classification/regression)",
            "Dashboard and report generation",
            "Basic SQL analytics and KPI tracking",
            "Data cleaning and preprocessing",
        ],
        resilient_aspects=[
            "Experiment design and causal inference",
            "Domain-specific statistical modeling",
            "Stakeholder communication and decision framing",
            "Novel research and methodology development",
            "Ethics, fairness, and bias auditing",
        ],
    ),
    "ai_engineer": RoleRiskProfile(
        base_risk=22,
        timeline_years=12,
        risk_label="Low",
        description=(
            "AI Engineers are building the very systems that automate other roles. "
            "Demand for this role is accelerating as every industry adopts AI. "
            "While low-code AI tools lower the barrier for simple use cases, "
            "production-grade AI systems still require deep expertise."
        ),
        most_at_risk=[
            "Prompt engineering for simple use cases",
            "Wrapper apps around foundation model APIs",
            "Basic RAG pipeline setup",
        ],
        resilient_aspects=[
            "Fine-tuning and training custom models",
            "AI safety, alignment, and evaluation",
            "Complex multi-agent system architecture",
            "Performance optimization and cost engineering",
            "Novel AI application design",
            "Regulatory compliance and responsible AI",
        ],
    ),
    "product_manager": RoleRiskProfile(
        base_risk=42,
        timeline_years=7,
        risk_label="Moderate",
        description=(
            "AI tools are automating market research, user analytics, A/B test analysis, "
            "and roadmap prioritization. However, stakeholder alignment, strategic vision, "
            "and cross-functional leadership remain deeply human. PMs who leverage AI for "
            "data-driven decisions while excelling at communication will thrive."
        ),
        most_at_risk=[
            "Market research and competitive analysis",
            "Basic data analysis and reporting",
            "Writing PRDs and specifications",
            "User survey design and analysis",
            "Roadmap documentation",
        ],
        resilient_aspects=[
            "Cross-functional leadership and alignment",
            "Strategic product vision and positioning",
            "Stakeholder management and negotiation",
            "Customer empathy and qualitative insights",
            "Go-to-market strategy",
        ],
    ),
    "data_analyst": RoleRiskProfile(
        base_risk=62,
        timeline_years=4,
        risk_label="High",
        description=(
            "Data Analysts face significant automation risk as AI can now write SQL, "
            "generate visualizations, and produce narrative insights from data. "
            "Analysts who evolve toward data engineering, advanced analytics, "
            "or domain expertise will remain valuable."
        ),
        most_at_risk=[
            "SQL query writing and optimization",
            "Dashboard creation and maintenance",
            "Routine reporting and KPI tracking",
            "Basic data visualization",
            "Data cleaning and formatting",
        ],
        resilient_aspects=[
            "Business domain expertise and context",
            "Framing the right questions to ask",
            "Communicating insights to non-technical stakeholders",
            "Data governance and quality strategy",
            "Cross-team data strategy",
        ],
    ),
    "devops_engineer": RoleRiskProfile(
        base_risk=35,
        timeline_years=8,
        risk_label="Moderate",
        description=(
            "AI is automating routine DevOps tasks like CI/CD pipeline setup, "
            "infrastructure-as-code generation, and basic monitoring configuration. "
            "However, complex system reliability, security architecture, and incident "
            "response require deep human judgment. Platform engineering is evolving, not disappearing."
        ),
        most_at_risk=[
            "Writing Dockerfiles and CI/CD pipelines",
            "Basic infrastructure provisioning",
            "Routine monitoring and alerting setup",
            "Standard deployment automation",
            "Configuration management",
        ],
        resilient_aspects=[
            "Complex system reliability engineering",
            "Security architecture and zero-trust design",
            "Incident response and post-mortem leadership",
            "Cost optimization at scale",
            "Platform strategy and developer experience",
        ],
    ),
    "frontend_developer": RoleRiskProfile(
        base_risk=48,
        timeline_years=6,
        risk_label="Moderate-High",
        description=(
            "AI coding assistants excel at generating UI components, CSS, and standard "
            "frontend patterns. v0, Bolt, and similar tools can scaffold entire interfaces. "
            "However, complex state management, accessibility, performance optimization, "
            "and design system architecture still require experienced developers."
        ),
        most_at_risk=[
            "Building standard UI components",
            "CSS styling and responsive layouts",
            "Converting designs to code",
            "Basic form handling and validation",
            "Simple CRUD interfaces",
        ],
        resilient_aspects=[
            "Complex state management and architecture",
            "Performance optimization and bundle analysis",
            "Accessibility (a11y) expertise",
            "Design system creation and governance",
            "Cross-browser and cross-platform challenges",
        ],
    ),
    "backend_developer": RoleRiskProfile(
        base_risk=40,
        timeline_years=7,
        risk_label="Moderate",
        description=(
            "AI tools handle boilerplate API code, CRUD operations, and standard patterns "
            "effectively. Backend developers focused on distributed systems, database "
            "optimization, and system architecture remain well-positioned. "
            "The role is shifting toward more complex engineering challenges."
        ),
        most_at_risk=[
            "CRUD API endpoint generation",
            "Boilerplate code and middleware",
            "Simple database queries",
            "Standard authentication flows",
            "Basic error handling",
        ],
        resilient_aspects=[
            "Distributed systems design",
            "Database optimization and scaling",
            "System architecture decisions",
            "Security and compliance engineering",
            "Performance tuning and profiling",
        ],
    ),
    "full_stack_developer": RoleRiskProfile(
        base_risk=44,
        timeline_years=6,
        risk_label="Moderate",
        description=(
            "Full-stack developers face moderate risk as AI tools can scaffold both "
            "frontend and backend code. However, the breadth of knowledge across the stack "
            "and ability to make holistic architecture decisions provides resilience. "
            "Those who go deep in specific areas while maintaining breadth are best positioned."
        ),
        most_at_risk=[
            "Scaffolding new applications",
            "Standard CRUD features end-to-end",
            "Basic integrations between services",
            "Routine bug fixes across the stack",
            "Simple deployment and hosting setup",
        ],
        resilient_aspects=[
            "End-to-end architecture decisions",
            "Complex feature design spanning the stack",
            "Performance optimization across layers",
            "Technical leadership and mentoring",
            "Rapid prototyping and product thinking",
        ],
    ),
    "ux_designer": RoleRiskProfile(
        base_risk=45,
        timeline_years=6,
        risk_label="Moderate",
        description=(
            "AI design tools can generate layouts, mockups, and even interactive prototypes "
            "from text prompts. However, deep user research, behavioral psychology, "
            "information architecture, and design strategy remain human strengths. "
            "Designers who combine AI tools with user empathy will be most valuable."
        ),
        most_at_risk=[
            "Basic wireframing and mockup creation",
            "Standard UI pattern application",
            "Visual design iteration",
            "Simple usability testing",
            "Icon and asset creation",
        ],
        resilient_aspects=[
            "User research and behavioral insights",
            "Information architecture and navigation design",
            "Design strategy and brand alignment",
            "Accessibility and inclusive design",
            "Complex interaction design and micro-interactions",
        ],
    ),
    "cybersecurity_analyst": RoleRiskProfile(
        base_risk=28,
        timeline_years=10,
        risk_label="Low-Moderate",
        description=(
            "While AI enhances threat detection and automates routine security monitoring, "
            "cybersecurity remains a highly adversarial domain where human judgment is critical. "
            "As AI creates new attack vectors, the need for skilled defenders grows. "
            "Security professionals who understand AI-powered threats are in high demand."
        ),
        most_at_risk=[
            "Routine log analysis and monitoring",
            "Standard vulnerability scanning",
            "Basic compliance checklist auditing",
            "Simple firewall rule management",
        ],
        resilient_aspects=[
            "Threat hunting and incident response",
            "Security architecture and zero-trust design",
            "Red teaming and penetration testing",
            "AI/ML security and adversarial defense",
            "Compliance strategy and risk assessment",
            "Security awareness and organizational culture",
        ],
    ),
    "cloud_architect": RoleRiskProfile(
        base_risk=25,
        timeline_years=10,
        risk_label="Low",
        description=(
            "Cloud Architects design complex multi-cloud and hybrid infrastructures that "
            "require deep understanding of cost, performance, security, and compliance tradeoffs. "
            "While AI can suggest configurations, the strategic decisions and organizational "
            "context needed for architecture remain human-driven."
        ),
        most_at_risk=[
            "Standard cloud resource provisioning",
            "Basic cost optimization recommendations",
            "Routine migration planning",
            "Simple architecture documentation",
        ],
        resilient_aspects=[
            "Multi-cloud and hybrid architecture strategy",
            "Complex cost optimization at scale",
            "Disaster recovery and business continuity planning",
            "Security and compliance architecture",
            "Vendor evaluation and technology selection",
            "Organizational cloud transformation leadership",
        ],
    ),
    "qa_engineer": RoleRiskProfile(
        base_risk=58,
        timeline_years=5,
        risk_label="Moderate-High",
        description=(
            "AI is rapidly automating test case generation, regression testing, and basic "
            "quality assurance tasks. QA Engineers focused on manual testing are most at risk. "
            "Those who shift toward test architecture, performance engineering, "
            "and quality strategy will maintain strong positioning."
        ),
        most_at_risk=[
            "Manual test case execution",
            "Writing basic automated test scripts",
            "Regression test maintenance",
            "Simple API testing",
            "Test documentation",
        ],
        resilient_aspects=[
            "Test architecture and strategy",
            "Performance and load testing engineering",
            "Security testing and penetration testing",
            "Quality culture and process improvement",
            "Complex integration and E2E test design",
        ],
    ),
}


# Skill-based risk modifiers
# Positive values INCREASE risk, negative values DECREASE risk
SKILL_RISK_MODIFIERS = {
    # Skills that reduce risk (make you harder to replace)
    "kubernetes": -4,
    "system design": -5,
    "mlops": -5,
    "rust": -3,
    "go": -3,
    "security": -4,
    "distributed systems": -5,
    "langchain": -3,
    "llm": -4,
    "transformers": -4,
    "rag": -3,
    "fine-tuning": -5,
    "causal inference": -5,
    "experiment design": -5,
    "pytorch": -3,
    "tensorflow": -3,

    # Skills that are more automatable (increase risk if they're your *only* skills)
    "sql": 2,
    "excel": 4,
    "tableau": 3,
    "power bi": 3,
    "basic python": 2,
    "html": 3,
    "css": 3,
    "wordpress": 5,
    "manual testing": 6,
}

# Experience-based risk modifiers
EXPERIENCE_RISK_MODIFIERS = [
    # (min_years, max_years, modifier)
    (0, 1, 8),      # Entry level: higher risk
    (1, 3, 4),      # Junior: moderate extra risk
    (3, 5, 0),      # Mid: baseline
    (5, 8, -5),     # Senior: lower risk (leadership, judgment)
    (8, 12, -10),   # Staff: significantly lower (architecture, strategy)
    (12, 100, -12), # Principal+: lowest (irreplaceable judgment)
]

# AI readiness modifiers
AI_READINESS_MODIFIERS = {
    "uses_ai_tools": -6,       # Already augmented by AI
    "modern_ai_stack": -8,     # Builds AI systems
    "no_ai_awareness": 10,     # Not adapting
}

# GitHub activity modifiers
GITHUB_RISK_MODIFIERS = {
    "active_oss": -3,          # Active open source = adaptable
    "ai_repos": -5,            # Building AI projects
    "no_github": 3,            # No public code presence
}

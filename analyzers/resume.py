"""
Resume Analyzer Module
Extracts structured data from PDF and DOCX resumes
"""

import re
from pathlib import Path
from typing import Optional
from dataclasses import dataclass, field
import fitz  # PyMuPDF
from docx import Document


@dataclass
class ResumeData:
    """Structured resume data"""
    raw_text: str = ""
    
    # Extracted fields
    skills: list[str] = field(default_factory=list)
    experience_years: float = 0.0
    companies: list[str] = field(default_factory=list)
    job_titles: list[str] = field(default_factory=list)
    education: list[dict] = field(default_factory=list)
    certifications: list[str] = field(default_factory=list)
    
    # Quality signals
    has_quantified_impact: bool = False
    impact_statements: list[str] = field(default_factory=list)
    project_count: int = 0
    
    # AI-era signals
    mentions_ai_tools: bool = False
    ai_tools_mentioned: list[str] = field(default_factory=list)


# Common tech skills to look for
TECH_SKILLS = {
    # Languages
    "python", "javascript", "typescript", "java", "c++", "c#", "go", "rust", 
    "ruby", "php", "swift", "kotlin", "scala", "r", "julia", "sql",
    
    # ML/AI
    "tensorflow", "pytorch", "keras", "scikit-learn", "pandas", "numpy",
    "hugging face", "transformers", "langchain", "llm", "gpt", "bert",
    "computer vision", "nlp", "deep learning", "machine learning",
    "neural networks", "reinforcement learning", "mlops",
    
    # Data
    "spark", "hadoop", "airflow", "dbt", "snowflake", "bigquery", 
    "redshift", "databricks", "kafka", "flink",
    
    # Cloud & DevOps
    "aws", "gcp", "azure", "docker", "kubernetes", "terraform",
    "ci/cd", "jenkins", "github actions", "mlflow",
    
    # Web & Backend
    "react", "vue", "angular", "node.js", "fastapi", "django", "flask",
    "graphql", "rest api", "microservices",
    
    # Databases
    "postgresql", "mysql", "mongodb", "redis", "elasticsearch",
    "cassandra", "dynamodb", "vector database", "pinecone", "weaviate",
}

# AI tools that signal modern workflow
AI_TOOLS = {
    "github copilot", "copilot", "chatgpt", "gpt-4", "claude", "anthropic",
    "cursor", "codeium", "tabnine", "amazon codewhisperer", "replit ai",
    "midjourney", "stable diffusion", "dall-e", "langchain", "llamaindex",
    "autogpt", "agents", "rag", "retrieval augmented"
}

# Big tech and notable companies
NOTABLE_COMPANIES = {
    "google", "meta", "facebook", "amazon", "apple", "microsoft", "netflix",
    "openai", "anthropic", "deepmind", "nvidia", "tesla", "stripe", "airbnb",
    "uber", "lyft", "twitter", "x corp", "linkedin", "salesforce", "adobe",
    "ibm", "oracle", "intel", "amd", "qualcomm", "spotify", "snap", "pinterest",
    "databricks", "snowflake", "palantir", "coinbase", "robinhood"
}


def extract_text_from_pdf(file_path: str) -> str:
    """Extract text from PDF file"""
    try:
        doc = fitz.open(file_path)
        text = ""
        for page in doc:
            text += page.get_text()
        doc.close()
        return text
    except Exception as e:
        return f"Error extracting PDF: {str(e)}"


def extract_text_from_docx(file_path: str) -> str:
    """Extract text from DOCX file"""
    try:
        doc = Document(file_path)
        text = "\n".join([para.text for para in doc.paragraphs])
        return text
    except Exception as e:
        return f"Error extracting DOCX: {str(e)}"


def extract_skills(text: str) -> list[str]:
    """Extract technical skills from resume text"""
    text_lower = text.lower()
    found_skills = []
    
    for skill in TECH_SKILLS:
        # Use word boundaries for accurate matching
        pattern = r'\b' + re.escape(skill) + r'\b'
        if re.search(pattern, text_lower):
            found_skills.append(skill)
    
    return sorted(list(set(found_skills)))


def extract_ai_tools(text: str) -> list[str]:
    """Extract AI tools mentioned in resume"""
    text_lower = text.lower()
    found_tools = []
    
    for tool in AI_TOOLS:
        if tool in text_lower:
            found_tools.append(tool)
    
    return sorted(list(set(found_tools)))


def extract_experience_years(text: str) -> float:
    """Estimate years of experience from resume"""
    # Look for explicit mentions
    patterns = [
        r'(\d+)\+?\s*years?\s*(?:of\s*)?experience',
        r'experience[:\s]*(\d+)\+?\s*years?',
        r'(\d+)\+?\s*years?\s*(?:in\s*)?(?:software|engineering|development)',
    ]
    
    for pattern in patterns:
        match = re.search(pattern, text.lower())
        if match:
            return float(match.group(1))
    
    # Count job entries as fallback (rough estimate)
    year_pattern = r'\b(19|20)\d{2}\b'
    years = re.findall(year_pattern, text)
    if len(years) >= 2:
        # Rough estimate based on date range
        return min(len(years) // 2, 15)
    
    return 0.0


def extract_companies(text: str) -> list[str]:
    """Extract notable companies from resume"""
    text_lower = text.lower()
    found_companies = []
    
    for company in NOTABLE_COMPANIES:
        pattern = r'\b' + re.escape(company) + r'\b'
        if re.search(pattern, text_lower):
            found_companies.append(company.title())
    
    return found_companies


def extract_impact_statements(text: str) -> list[str]:
    """Extract quantified impact statements"""
    # Look for statements with numbers/percentages
    patterns = [
        r'[^.]*\b\d+%[^.]*\.',
        r'[^.]*\$\d+[KMB]?[^.]*\.',
        r'[^.]*\b\d+x\b[^.]*\.',
        r'[^.]*increased[^.]*\d+[^.]*\.',
        r'[^.]*reduced[^.]*\d+[^.]*\.',
        r'[^.]*improved[^.]*\d+[^.]*\.',
        r'[^.]*saved[^.]*\d+[^.]*\.',
        r'[^.]*grew[^.]*\d+[^.]*\.',
    ]
    
    impacts = []
    for pattern in patterns:
        matches = re.findall(pattern, text, re.IGNORECASE)
        impacts.extend(matches)
    
    # Clean up and dedupe
    impacts = [imp.strip() for imp in impacts if len(imp) > 20]
    return list(set(impacts))[:10]  # Limit to top 10


def extract_education(text: str) -> list[dict]:
    """Extract education information"""
    education = []
    
    # Degree patterns
    degree_patterns = [
        (r'\b(Ph\.?D\.?|Doctor(?:ate)?)\b.*?(?:in\s+)?([\w\s]+?)(?:\s+from|\s+at|\s*,|\s*\n)', 'PhD'),
        (r'\b(M\.?S\.?|Master(?:\'s)?)\b.*?(?:in\s+)?([\w\s]+?)(?:\s+from|\s+at|\s*,|\s*\n)', 'Masters'),
        (r'\b(B\.?S\.?|Bachelor(?:\'s)?)\b.*?(?:in\s+)?([\w\s]+?)(?:\s+from|\s+at|\s*,|\s*\n)', 'Bachelors'),
        (r'\b(MBA)\b', 'MBA'),
    ]
    
    for pattern, degree_type in degree_patterns:
        matches = re.findall(pattern, text, re.IGNORECASE)
        for match in matches:
            if isinstance(match, tuple):
                education.append({
                    'degree': degree_type,
                    'field': match[1].strip() if len(match) > 1 else 'Unknown'
                })
            else:
                education.append({'degree': degree_type, 'field': 'Unknown'})
    
    return education


def count_projects(text: str) -> int:
    """Count number of projects mentioned"""
    project_indicators = [
        r'\bproject[s]?\b',
        r'\bbuilt\b',
        r'\bdeveloped\b',
        r'\bcreated\b',
        r'\bimplemented\b',
        r'\bdesigned\b',
        r'\blaunched\b',
    ]
    
    count = 0
    for pattern in project_indicators:
        matches = re.findall(pattern, text.lower())
        count += len(matches)
    
    return min(count // 2, 20)  # Normalize


def analyze_resume(file_path: str) -> ResumeData:
    """Main function to analyze a resume file"""
    path = Path(file_path)
    
    # Extract raw text based on file type
    if path.suffix.lower() == '.pdf':
        raw_text = extract_text_from_pdf(file_path)
    elif path.suffix.lower() in ['.docx', '.doc']:
        raw_text = extract_text_from_docx(file_path)
    else:
        raw_text = path.read_text()
    
    # Extract all components
    skills = extract_skills(raw_text)
    ai_tools = extract_ai_tools(raw_text)
    impact_statements = extract_impact_statements(raw_text)
    
    return ResumeData(
        raw_text=raw_text,
        skills=skills,
        experience_years=extract_experience_years(raw_text),
        companies=extract_companies(raw_text),
        job_titles=[],  # Would need NER for accurate extraction
        education=extract_education(raw_text),
        certifications=[],  # Would need more sophisticated extraction
        has_quantified_impact=len(impact_statements) > 0,
        impact_statements=impact_statements,
        project_count=count_projects(raw_text),
        mentions_ai_tools=len(ai_tools) > 0,
        ai_tools_mentioned=ai_tools,
    )


def analyze_resume_text(text: str) -> ResumeData:
    """Analyze resume from raw text (for API/paste input)"""
    skills = extract_skills(text)
    ai_tools = extract_ai_tools(text)
    impact_statements = extract_impact_statements(text)
    
    return ResumeData(
        raw_text=text,
        skills=skills,
        experience_years=extract_experience_years(text),
        companies=extract_companies(text),
        job_titles=[],
        education=extract_education(text),
        certifications=[],
        has_quantified_impact=len(impact_statements) > 0,
        impact_statements=impact_statements,
        project_count=count_projects(text),
        mentions_ai_tools=len(ai_tools) > 0,
        ai_tools_mentioned=ai_tools,
    )

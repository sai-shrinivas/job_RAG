"""Ollama-backed resume extraction and job ranking."""
import json
import os
import re

from dotenv import load_dotenv
from ollama import chat

load_dotenv()
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen3-coder:480b-cloud")


def _json_object(raw):
    if not raw:
        return None
    cleaned = raw.replace("```json", "").replace("```", "").strip()
    match = re.search(r"\{.*\}", cleaned, re.DOTALL)
    if not match:
        return None
    try:
        value = json.loads(match.group(0))
        return value if isinstance(value, dict) else None
    except json.JSONDecodeError:
        return None


def extract_details(text: str) -> dict:
    """Extract structured resume details without inventing missing information."""
    if not text or not text.strip():
        raise ValueError("Resume text is empty")
    prompt = f"""Extract the following fields from this resume as one valid JSON object:
name, email, phone number, country, skills, experience, projects, education qualifications,
certifications, languages known, job preferences.
Use null for missing scalar fields and arrays for multiple values. Do not invent details.
Return JSON only.

RESUME:
{text}
"""
    response = chat(model=OLLAMA_MODEL, messages=[{"role": "user", "content": prompt}], format="json")
    result = _json_object(response.message.content)
    if result is None:
        raise ValueError("The configured Ollama model did not return valid resume JSON.")
    return result


def generate_content(resume: str, similar: str, query: str = None) -> str:
    """Rank retrieved jobs and return a valid JSON array of recommendations."""
    extra = query.strip() if query else "No additional preferences supplied."
    prompt = f"""You are a careful job recommendation assistant.
Recommend up to five unique jobs using ONLY the retrieved jobs below. Never invent a job,
company, URL, date, skill, or requirement. Rank by skills, experience, domain and location fit.
If fewer than five suitable jobs exist, return fewer. If information is missing, use null.
Return ONLY a valid JSON array. Each item must have:
rank, title, company, location, job_type, experience, posted_at, url, description, reason.
Do not include markdown fences or text outside the JSON array.

CANDIDATE RESUME:
{resume}

ADDITIONAL PREFERENCES:
{extra}

RETRIEVED JOBS:
{similar}
"""
    response = chat(model=OLLAMA_MODEL, messages=[{"role": "user", "content": prompt}], format="json")
    return response.message.content

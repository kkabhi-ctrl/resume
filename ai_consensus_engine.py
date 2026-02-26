import os
import json
import asyncio
from groq import Groq
from dotenv import load_dotenv
STAGE_BASELINES = {
    "intern": 0,
    "junior": 1,
    "mid_level": 2,
    "senior": 3,
    "lead": 4,
    "manager": 5,
    "director": 6
}

load_dotenv()

# Initialize Groq Client (The Sole Intelligence Provider)
groq_api_key = os.getenv("GROQ_API_KEY")
groq_client = Groq(api_key=groq_api_key) if groq_api_key else None

def get_ai_consensus(text, task_type="full_audit", domain_hint="General"):
    """
    Industrial-Grade Groq Forensic Engine.
    Executes deep forensic analysis using Llama-3.3-70b.
    """
    if not groq_client:
        return {
            "consensus_score": 0,
            "disagreement_points": ["Critical: Groq API key missing."],
            "unified_data": {},
            "models_used": []
        }

    # Execute Forensic Audit
    result = call_groq_audit(text, task_type, domain_hint)
    
    if not result:
        return {
            "consensus_score": 0,
            "disagreement_points": ["Critical: Groq Audit failed."],
            "unified_data": {},
            "models_used": []
        }

    return {
        "consensus_score": result.get("confidence_score", 70),
        "disagreement_points": [],
        "disagreements": [],
        "unified_data": result,
        "data": result,
        "models_used": ["groq-llama-3.3-70b"]
    }

def call_groq_audit(text, task_type, domain_hint):
    """Executes high-speed forensic audit via Groq Cloud using Llama-3.3-70b."""
    prompt = f"""
    [TASK: FORENSIC_RESUME_INTELLIGENCE_AUDIT]
    Domain Context: {domain_hint}
    
    You are a Senior Forensic Auditor. Your goal is to separate "buzzword padding" from "actual expertise".
    
    CRITICAL ANALYSIS REQUIREMENTS:
    1. PROPORTIONALITY: Does the candidate claim "Expert" status but only describe basic tasks? 
    2. DEPTH: Look for specific metrics (revenue, latency, scale, team size).
    3. AUTHENTICITY: Identify generic AI-generated summary patterns or standard templates.
    
    Target Data (JSON ONLY):
    - identity: {{ full_name, email, phone, location }}
    - skills: ["skill1", "skill2", ...]
    - experience: [{{ role, company, years_active, key_achievement_metric }}]
    - education: [{{ degree, institution, year }}]
    - certifications: ["cert1", "cert2", ...]
    - career_progression: "1-sentence summary of their professional growth or stagnation."
    - high_intensity_claims: [{{ claim: "...", supporting_evidence_found: true/false, evidence_quality: "low/mid/high" }}]
    - technology_expertise: [{{ tech: "...", proficiency_level: "...", evidence_source: "..." }}]
    - forensic_narrative: "A 4-sentence brutally honest forensic audit. Start with a verdict. Highlight one deep strength and one suspicious consistency gap."
    - risk_level: "low" | "medium" | "high" | "critical"
    - confidence_score: 0-100 (Be skeptical. If text is short or generic, score low.)
    
    Source Text:
    ---
    {text[:30000]}
    ---
    """
    try:
        if groq_client is None:
            raise ValueError("Groq client is not initialized")
        completion = groq_client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": "You are a Senior Forensic Recruitment Analyst. You detect fabrication, inflation, and expertise markers with 99% accuracy. Return JSON ONLY."},
                {"role": "user", "content": prompt}
            ],
            response_format={"type": "json_object"},
            temperature=0.1
        )
        content = completion.choices[0].message.content
        return json.loads(content) if content else None
    except Exception as e:
        print(f"Groq Forensic Fault: {e}")
        return None

def classify_career_stage(resume_text):
    """
    Temporary stub function to prevent runtime import error.
    Replace with real logic later.
    """

    if not resume_text:
        return "unknown"

    experience_keywords = ["intern", "junior", "senior", "lead", "manager", "director"]

    for word in experience_keywords:
        if word in resume_text.lower():
            return word

    return "mid_level"
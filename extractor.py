import os
import re
import json
from dotenv import load_dotenv
from google import genai

load_dotenv()

def extract_deterministic(text):
    """Primary layer: Extracts Email, GitHub, and LinkedIn using safe regex patterns."""
    results = {
        "name": None,
        "email": None,
        "github": None,
        "linkedin": None,
        "methods": {}
    }

    # 1. Email Regex (Production Safe)
    email_pattern = r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+'
    emails = re.findall(email_pattern, text)
    if emails:
        results["email"] = emails[0]
        results["methods"]["email"] = "regex"

    # 2. GitHub URL Regex (Handles variants)
    github_pattern = r'(https?://(?:www\.)?github\.com/[a-zA-Z0-9-]+/?(?:\?.*)?)'
    githubs = re.findall(github_pattern, text)
    if githubs:
        # Clean trailing slashes or punctuation
        results["github"] = githubs[0].rstrip('/.,')
        results["methods"]["github"] = "regex"

    # 3. LinkedIn URL (Deterministic Engine)
    from linkedin_engine import extract_linkedin
    lh_res = extract_linkedin(text)
    if lh_res["linkedin_url"]:
        results["linkedin"] = lh_res["linkedin_url"]
        results["linkedin_slug"] = lh_res["linkedin_slug"]
        results["methods"]["linkedin"] = "regex"

    # 4. Heuristic Name Extraction
    # Priority: First 2-4 words that are capitalized and not common headers
    lines = [line.strip() for line in text.split('\n') if line.strip()]
    header_blacklist = {"RESUME", "CURRICULUM VITAE", "CONTACT", "EXPERIENCE", "EDUCATION", "SUMMARY"}
    
    for line in lines[:5]: # Check first 5 lines
        if line.upper() in header_blacklist:
            continue
        # Pattern: 2 to 4 capitalized words
        if re.match(r'^[A-Z][a-z]+(?:\s[A-Z][a-z]+){1,3}$', line):
            results["name"] = line
            results["methods"]["name"] = "rules"
            break

    return results

def extract_info_from_text(text):
    """Hybrid Engine: Deterministic first, AI Fallback second."""
    
    # Layer 1: Deterministic
    data = extract_deterministic(text)
    
    # Layer 2: LLM Fallback (only for missing fields)
    missing_fields = [k for k, v in data.items() if v is None and k != "methods"]
    
    if missing_fields:
        ai_data = call_gemini_fallback(text, missing_fields)
        for field in missing_fields:
            if ai_data.get(field):
                data[field] = ai_data[field]
                data["methods"][field] = "ai_fallback"

    # Final cleanup (guarantee dictionary)
    return {
        "name": data.get("name") or "",
        "email": data.get("email") or "",
        "github": data.get("github") or "",
        "linkedin": data.get("linkedin") or "",
        "extraction_method": data.get("methods", {})
    }

def call_gemini_fallback(text, fields):
    """Fallback layer using Gemini 1.5 Flash."""
    try:
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            return {}

        client = genai.Client(api_key=api_key)
        field_list = ", ".join(fields)
        
        prompt = f"""
        Extract the following MISSING fields from the resume text: {field_list}
        Return ONLY valid JSON.
        Format:
        {{
            {", ".join([f'"{f}": ""' for f in fields])}
        }}
        Resume: {text[:4000]} # Truncate for efficiency
        """

        response = client.models.generate_content(
            model="gemini-1.5-flash",
            contents=prompt,
        )

        raw_content = response.text or ""
        raw_text = raw_content.strip().replace("```json", "").replace("```", "").strip()
        return json.loads(raw_text)
    except Exception as e:
        print(f"AI Fallback Error: {e}")
        return {}
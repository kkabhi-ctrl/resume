import re
import os
import json
from google import genai
from dotenv import load_dotenv

load_dotenv()

def verify_skill_alignment(resume_text, github_data):
    """
    Compare Resume Claims vs GitHub Evidence.
    Maps resume keywords to GitHub topics, descriptions, and languages.
    """
    alignment_score = 0
    matches = []
    mismatches = []
    
    # 1. Extract potential skills from resume (Simple keyword based for now)
    common_skills = {"python", "javascript", "react", "machine learning", "nlp", "blockchain", "solidity", "rust", "go", "java", "tensorflow", "pytorch", "aws", "docker"}
    found_in_resume = {s for s in common_skills if s in resume_text.lower()}
    
    # 2. Extract evidence from GitHub
    github_evidence = set()
    if github_data.get("exists"):
        for repo in github_data.get("repos", []):
            github_evidence.update([t.lower() for t in repo.get("topics", [])])
            if repo.get("description"):
                github_evidence.update(re.findall(r'\w+', repo.get("description").lower()))
    
    # 3. Compute Alignment
    for skill in found_in_resume:
        if any(skill in ev for ev in github_evidence):
            matches.append(skill)
            alignment_score += 1
        else:
            mismatches.append(skill)
            
    # Normalize score (Max 25)
    final_score = min(25, len(matches) * 5)
    
    return {
        "score": final_score,
        "matches": matches,
        "mismatches": mismatches,
        "verified_tech_stack": list(matches)
    }

def analyze_timeline_consistency(resume_text):
    """
    Resume Consistency Analyzer: Detects unrealistic timelines.
    """
    warnings = []
    points = 25
    
    # Extract years (4 digit numbers starting with 19 or 20)
    years = [int(y) for y in re.findall(r'\b(19\d{2}|20\d{2})\b', resume_text)]
    
    if years:
        min_year = min(years)
        max_year = max(years)
        span = max_year - min_year
        
        # If experience span is > 10 years but graduation is very recent (Simulated Check)
        # This needs better extraction, but for now we look for range anomalies
        if span > 15:
            warnings.append("Exceptionally long career span detected (Possible seniority inflation)")
            points -= 10
            
    # Check for keywords related to graduation vs experience
    if "graduated" in resume_text.lower() or "degree" in resume_text.lower():
        # Heuristic: If experience dates predates likely graduation too much
        pass

    return {
        "score": max(0, points),
        "warnings": warnings
    }

def check_writing_patterns(resume_text):
    """
    Writing Pattern Authenticity Check.
    Detects buzzword density and keyword repetition.
    """
    buzzwords = ["synergy", "dynamic", "motivated", "passionate", "thought leader", "leveraged", "streamlined", "impactful"]
    found_buzz = [b for b in buzzwords if b in resume_text.lower()]
    
    density = len(found_buzz) / (len(resume_text.split()) / 100) # Buzzwords per 100 words
    
    points = 25
    flags = []
    if density > 5:
        flags.append("High buzzword density detected")
        points -= 10
        
    # Check for repetition
    words = resume_text.lower().split()
    if len(words) > 50:
        word_counts = {}
        for w in words:
            if len(w) > 5: # Only long words
                word_counts[w] = word_counts.get(w, 0) + 1
        
        repetition = [w for w, c in word_counts.items() if c > 10]
        if repetition:
            flags.append(f"Excessive repetition of technical keywords: {', '.join(repetition[:3])}")
            points -= 5

    return {
        "score": max(0, points),
        "flags": flags
    }

def estimate_capability(resume_text, github_data):
    """
    AI Capability Estimator: Beginner, Intermediate, Advanced.
    """
    level = "Beginner"
    confidence = 70
    
    if github_data.get("exists"):
        repos = github_data.get("repos_count", 0)
        followers = github_data.get("followers", 0)
        
        if repos > 15 and followers > 5:
            level = "Advanced"
        elif repos > 5:
            level = "Intermediate"
            
    # AI Fallback for nuanced detection
    # (In a real implementation, we'd use Gemini here to analyze code complexity)
    
    return {
        "technical_level": level,
        "confidence": confidence
    }

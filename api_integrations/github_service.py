import os
import requests
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")

def fetch_github_signals(handle):
    """
    Industrial-Grade GitHub Signal Provider.
    Calculates language distribution, activity index, and account maturity.
    """
    if not handle:
        return {"exists": False, "status": "skipped", "reasoning": "No handle provided"}

    headers = {}
    if GITHUB_TOKEN:
        headers["Authorization"] = f"token {GITHUB_TOKEN}"

    try:
        # 1. Primary User Data
        user_url = f"https://api.github.com/users/{handle}"
        user_resp = requests.get(user_url, headers=headers, timeout=10)
        
        if user_resp.status_code != 200:
            return {"exists": False, "status": "failed", "error": f"GitHub returned {user_resp.status_code}"}
        
        user_data = user_resp.json()
        
        # 2. Deep Repository Profile
        repo_url = f"https://api.github.com/users/{handle}/repos?sort=updated&per_page=50"
        repos_resp = requests.get(repo_url, headers=headers, timeout=10)
        repos = repos_resp.json() if repos_resp.status_code == 200 else []
        
        # 3. Calculation Logic
        languages = {}
        activity_index = 0
        latest_commit = "1970-01-01T00:00:00Z"
        
        for r in repos:
            # Language Aggregation
            lang = r.get("language")
            if lang:
                languages[lang] = languages.get(lang, 0) + 1
            
            # Activity Tracking (Last Update)
            upd = r.get("updated_at")
            if upd and upd > latest_commit:
                latest_commit = upd

        # 4. Score Computation
        # Account Maturity (Years)
        created_at = datetime.strptime(user_data["created_at"], "%Y-%m-%dT%H:%M:%SZ")
        age_years = (datetime.now() - created_at).days / 365
        maturity_score = min(100, round(age_years * 20)) # 100 if 5 years old
        
        # Activity Score (Recency)
        last_dt = datetime.strptime(latest_commit, "%Y-%m-%dT%H:%M:%SZ")
        days_since_active = (datetime.now() - last_dt).days
        activity_score = max(0, 100 - days_since_active) # Degrades daily
        
        return {
            "exists": True,
            "status": "success",
            "profile": {
                "handle": handle,
                "public_repos": user_data.get("public_repos", 0),
                "followers": user_data.get("followers", 0),
                "created_at": user_data.get("created_at")
            },
            "metrics": {
                "languages": languages,
                "activity_score": activity_score,
                "account_maturity_score": maturity_score,
                "repo_count": user_data.get("public_repos", 0),
                "account_created_year": created_at.year,
                "last_commit_days_ago": days_since_active
            },
            "reasoning": f"GitHub verified: {age_years:.1f}yr tenure, {activity_score}% recent activity."
        }
    except Exception as e:
        print(f"GitHub API Error: {e}")
        return {"exists": None, "status": "error", "error": str(e)}

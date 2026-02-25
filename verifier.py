import requests
import re

def verify_github(url):
    """Deep GitHub Verification: Profile, Repos, and Metadata."""
    if not url:
        return {"exists": False}
    
    username = url.split('/')[-1]
    api_url = f"https://api.github.com/users/{username}"
    
    try:
        response = requests.get(api_url, timeout=5)
        if response.status_code == 200:
            data = response.json()
            
            # Fetch Repos for Skill Analysis
            repos_url = data.get("repos_url")
            repos_data = []
            languages = set()
            if repos_url:
                repo_resp = requests.get(repos_url, timeout=5)
                if repo_resp.status_code == 200:
                    for repo in repo_resp.json()[:10]: # Check last 10 repos
                        lang = repo.get("language")
                        if lang: languages.add(lang)
                        repos_data.append({
                            "name": repo.get("name"),
                            "description": repo.get("description"),
                            "topics": repo.get("topics", []),
                            "updated_at": repo.get("updated_at"),
                            "language": lang
                        })

            return {
                "exists": True,
                "username": username,
                "repos_count": data.get("public_repos", 0),
                "followers": data.get("followers", 0),
                "name_on_profile": data.get("name", ""),
                "profile_url": url,
                "repos": repos_data,
                "languages": list(languages),
                "created_at": data.get("created_at")
            }
    except Exception as e:
        print(f"GitHub API Error: {e}")
    
    return {"exists": False}

def verify_linkedin(url):
    """Smart Reachability Check for LinkedIn."""
    if not url:
        return {"exists": False}
    
    try:
        # LinkedIn often returns 999 or 403 for bots, but we can check format
        is_valid_format = bool(re.search(r'linkedin\.com/in/[a-zA-Z0-9-]+', url))
        
        # Reachability check (Best effort)
        response = requests.get(url, timeout=5, headers={"User-Agent": "Mozilla/5.0"})
        reachable = response.status_code in [200, 999, 403] # 999 is LinkedIn's specific rate limit code
        
        return {
            "exists": reachable and is_valid_format,
            "url": url,
            "disclaimer": "LinkedIn verification limited due to platform restrictions."
        }
    except:
        return {"exists": False, "disclaimer": "Connection failed."}

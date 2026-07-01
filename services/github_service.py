import os
import requests
from typing import Dict, Any
from utils.helpers import parse_github_url

class GitHubService:
    def __init__(self):
        self.token = os.environ.get("GITHUB_TOKEN")
        self.headers = {
            "Accept": "application/vnd.github.v3+json",
        }
        if self.token:
            self.headers["Authorization"] = f"token {self.token}"
            
    def extract_data(self, repo_url: str) -> Dict[str, Any]:
        owner, repo = parse_github_url(repo_url)
        if not owner or not repo:
            raise ValueError("Invalid GitHub URL format. Expected: https://github.com/owner/repo")
            
        base_url = f"https://api.github.com/repos/{owner}/{repo}"
        
        # 1. Fetch Repository Metadata
        repo_resp = requests.get(base_url, headers=self.headers)
        if repo_resp.status_code == 404:
            raise ValueError("Repository not found or is private.")
        repo_resp.raise_for_status()
        repo_meta = repo_resp.json()
        
        # 2. Fetch Commits (First 100 max)
        commits_url = f"{base_url}/commits?per_page=100"
        commits_resp = requests.get(commits_url, headers=self.headers)
        commits_data = commits_resp.json() if commits_resp.status_code == 200 else []
        
        # 3. Fetch Contributors
        contributors_url = f"{base_url}/contributors?per_page=100"
        contributors_resp = requests.get(contributors_url, headers=self.headers)
        contributors_data = contributors_resp.json() if contributors_resp.status_code == 200 else []
        
        # 4. Fetch File Structure (Default branch tree)
        default_branch = repo_meta.get("default_branch", "main")
        tree_url = f"{base_url}/git/trees/{default_branch}?recursive=1"
        tree_resp = requests.get(tree_url, headers=self.headers)
        tree_data = tree_resp.json() if tree_resp.status_code == 200 else {"tree": []}
        
        # 5. Fetch README
        import base64
        readme_url = f"{base_url}/readme"
        readme_resp = requests.get(readme_url, headers=self.headers)
        readme_text = ""
        if readme_resp.status_code == 200:
            readme_data = readme_resp.json()
            if readme_data.get("encoding") == "base64":
                readme_text = base64.b64decode(readme_data["content"]).decode("utf-8", errors="ignore")

        return {
            "name": repo_meta.get("name"),
            "size_kb": repo_meta.get("size"),
            "stars": repo_meta.get("stargazers_count"),
            "forks": repo_meta.get("forks_count"),
            "created_at": repo_meta.get("created_at"),
            "updated_at": repo_meta.get("updated_at"),
            "recent_commits_count": len(commits_data),
            "commits_sample": [
                {
                    "sha": c.get("sha"),
                    "date": c.get("commit", {}).get("author", {}).get("date"),
                    "message": c.get("commit", {}).get("message"),
                    "author": c.get("commit", {}).get("author", {}).get("name")
                } for c in commits_data[:10]
            ],
            "contributors_count": len(contributors_data),
            "file_structure": [item["path"] for item in tree_data.get("tree", []) if item.get("type") == "blob"],
            "readme_text": readme_text
        }

    def fetch_source_files(self, repo_url: str, file_paths: list) -> Dict[str, str]:
        """Fetches the raw content of up to 5 source files for analysis."""
        owner, repo = parse_github_url(repo_url)
        files = {}
        allowed_exts = ('.py', '.js', '.ts', '.java', '.cpp', '.c', '.cs', '.go', '.rb', '.php', '.rs')
        for path in file_paths:
            if not path.endswith(allowed_exts):
                continue
            url = f"https://api.github.com/repos/{owner}/{repo}/contents/{path}"
            resp = requests.get(url, headers=self.headers)
            if resp.status_code == 200:
                import base64
                data = resp.json()
                if data.get("encoding") == "base64":
                    files[path] = base64.b64decode(data["content"]).decode("utf-8", errors="ignore")
            # Limit to top 5 Python files to prevent massive API usage/rate limits
            if len(files) >= 5:
                break
        return files

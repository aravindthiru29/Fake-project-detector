import re
from typing import Tuple, Optional

def parse_github_url(url: str) -> Tuple[Optional[str], Optional[str]]:
    """
    Parses a GitHub URL and returns the (owner, repo) tuple.
    Example: 'https://github.com/user/repo' -> ('user', 'repo')
    """
    pattern = r"github\.com/([^/]+)/([^/]+)"
    match = re.search(pattern, url)
    if match:
        owner = match.group(1)
        repo = match.group(2).replace('.git', '')
        # Handle cases where there might be extra paths, e.g. github.com/user/repo/tree/...
        repo = repo.split('/')[0]
        return owner, repo
    return None, None

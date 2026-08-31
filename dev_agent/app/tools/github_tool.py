import os
import base64
from github import Github

def create_github_incident(title: str, diagnostic_report: str) -> str:
    """Creates an incident ticket on GitHub."""
    token = os.environ.get("GITHUB_TOKEN")
    repo_name = os.environ.get("GITHUB_REPO")
    if not token or not repo_name:
        return f"MOCK GITHUB ISSUE: Created issue '[INCIDENT] {title}'"
    
    g = Github(token)
    repo = g.get_repo(repo_name)
    issue = repo.create_issue(title=f"[INCIDENT] {title}", body=diagnostic_report, labels=["incident", "automated-fix"])
    return f"SUCCESS: GitHub Issue #{issue.number} created."

def commit_post_mortem(alert_id: str, markdown_content: str) -> str:
    """Commits an automated Post-Mortem RCA Markdown document into the GitHub repo docs folder."""
    token = os.environ.get("GITHUB_TOKEN")
    repo_name = os.environ.get("GITHUB_REPO")
    file_path = f"docs/post-mortems/RCA-{alert_id}.md"
    
    if not token or not repo_name:
        return f"MOCK GITHUB COMMIT: Committed post-mortem file '{file_path}'"
    
    g = Github(token)
    repo = g.get_repo(repo_name)
    commit_message = f"docs: add automated post-mortem for incident {alert_id}"
    
    try:
        repo.create_file(file_path, commit_message, markdown_content, branch="main")
        return f"SUCCESS: Post-Mortem committed to GitHub at {file_path}"
    except Exception as e:
        return f"ERROR committing post-mortem to GitHub: {str(e)}"
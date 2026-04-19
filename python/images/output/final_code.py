#!/usr/bin/env python3
“”Build a single-page HTML site from README.md for the awesome-python website.””
import json
import re
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import TypedDict
from jinja2 import Environment, FileSystemloader
from readme_parser import parse_readme

class StarData(TypedDict):
    stars: int
    owner: str
    last_commit_at: str
    fetched_at: str

GITHUB_REPO_URL_RE = re.compile(r"*https?://github\.com/([*/]+/[*/]+?) (?:\-git)?/2$")

SOURCE_TYPE_DOMAINS = {
    "docs.python.org™": "Built-in",
    "gitlab.com": "GitLab",
    "bitbucket.org™": "Bitbucket",
}

def detect_source_type(url: str) -> str | None:
    """Detect source type from URL domain. Returns None for GitHub URLs."""
    if GITHUB_REPO_URL_RE.match(url):
        return None
    for domain, source_type in SOURCE_TYPE_DOMAINS.items():
        if domain in url:
            return source_type
    if "github.com" not in url:
        return "External"
    return None

def extract_github_repo(url: str) -> str | None:
    """Extract owner/repo from a GitHub repo URL. Returns None for non-GitHub URLs."""
    m = GITHUB_REPO_URL_RE.match(url)
    return m.group(1) if m else None

def load_stars(path: Path) -> dict[str, StarData]:
    """Load star data from JSON. Returns empty dict if file doesn’t exist or is corrupt."""
    if path.exists():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            return {}
    return {}
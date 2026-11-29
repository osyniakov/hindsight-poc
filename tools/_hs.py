"""Shared helpers for the Hindsight tools (client construction, frontmatter)."""
import os, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load_env():
    """Load .env (simple KEY=VALUE) without overriding the real environment."""
    f = ROOT / ".env"
    if f.exists():
        for line in f.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())


def client():
    load_env()
    try:
        from hindsight_client import Hindsight
    except ImportError:
        sys.exit("hindsight-client missing: pip install -r requirements.txt")
    return Hindsight(
        base_url=os.environ.get("HINDSIGHT_URL", "http://localhost:8888"),
        api_key=os.environ.get("HINDSIGHT_API_KEY") or None,
    )


def bank_id():
    load_env()
    return os.environ.get("HINDSIGHT_BANK", "team-kb")


def frontmatter(text):
    """Return (dict, body) for a minimal YAML frontmatter (scalars and [a, b] lists)."""
    m = re.match(r"---\n(.*?)\n---\n?", text, re.S)
    if not m:
        return {}, text
    fm = {}
    for line in m.group(1).splitlines():
        if ":" in line and not line.startswith((" ", "#")):
            k, v = line.split(":", 1)
            v = v.split("#")[0].strip() if "[" in v else v.strip()
            if v.startswith("[") and v.endswith("]"):
                fm[k.strip()] = [x.strip() for x in v[1:-1].split(",") if x.strip()]
            else:
                fm[k.strip()] = v
    return fm, text[m.end():]

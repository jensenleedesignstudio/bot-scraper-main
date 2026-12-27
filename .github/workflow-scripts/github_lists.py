"""Read internship tables from other public GitHub repositories.

Sources are listed in github_lists.json as {"repo": "owner/name", "file":
"README.md"}. Any file with a Markdown table that has Company, a Role or
Position, Location, and a link column works; column order does not matter.
Only Canadian roles are kept, since the other watchers already cover the US.

Each repo is shallow-cloned: raw.githubusercontent.com rate-limits shared
Actions runners. Nothing in a cloned repo is ever executed.
"""

import html
import json
import os
import re
import subprocess
import sys
import tempfile
import urllib.parse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from job_filters import region, wanted_title

LISTS_PATH = Path(__file__).resolve().parent / "github_lists.json"
REPO_RE = re.compile(r"[A-Za-z0-9][\w.-]*/[\w.-]+")
URL_RE = re.compile(r'\]\((https?://[^)\s]+)\)|href="(https?://[^"]+)"')
MD_LINK_RE = re.compile(r"!?\[([^\]]*)\]\([^)]*\)")
SPACE_RE = re.compile(r"\s+")
CLOSED_RE = re.compile(r"🔒|\bclosed\b", re.I)
TRACKING = ("utm_", "ref", "source", "gh_src")


def clean(cell: str) -> str:
    cell = re.sub(r"<br\s*/?>|</br>", " · ", cell, flags=re.I)
    cell = re.sub(r"<summary>.*?</summary>", "", cell, flags=re.I | re.S)
    cell = MD_LINK_RE.sub(r"\1", cell)
    cell = html.unescape(re.sub(r"<[^>]+>", "", cell))
    cell = re.sub(r"[*`🔥🛂🎓🇺🇸🇨🇦]", "", cell)
    return SPACE_RE.sub(" ", cell).strip(" ·")


def clean_url(url: str) -> str:
    parts = urllib.parse.urlsplit(html.unescape(url))
    query = [
        (k, v) for k, v in urllib.parse.parse_qsl(parts.query)
        if not k.lower().startswith(TRACKING)
    ]
    return urllib.parse.urlunsplit(
        parts._replace(query=urllib.parse.urlencode(query), fragment="")
    ).rstrip("/")


ALIASES = {"royal bank": "rbc", "bank of": "bmo", "sun life": "sunlife"}
# First words too common to identify a company on their own.
GENERIC = {"the", "bank", "royal", "canadian", "canada", "capital", "black",
           "sun", "general", "national", "city", "university", "physical",
           "modern", "scale", "open", "one", "north", "new"}
FILLER_RE = re.compile(
    r"\b(summer|winter|fall|spring|january|may|september|20\d\d|fy\d\d|months?|"
    r"internships?|interns?|co-?op|students?|opportunities|toronto|montreal|"
    r"vancouver|canada|can|office|coming|soon|early|careers|and|or|for|of|the|"
    r"i|in|to|with|\d+)\b"
)


def fuzzy_key(company: str, title: str, location: str) -> str:
    """Same job across sources that word it differently: ignores the term,
    duration, punctuation, and exact address, but keeps the region. Errs
    toward a repeat rather than hiding a different job."""
    words = re.findall(r"[a-z0-9]+", company.lower())
    pair = " ".join(words[:2])
    if pair in ALIASES:
        name = ALIASES[pair]
    else:
        name = "".join(words[:2]) if words[:1] and words[0] in GENERIC else "".join(words[:1])
    title = FILLER_RE.sub(" ", re.sub(r"\([^)]*\)", " ", title.lower()))
    title = re.sub(r"\bengineering\b", "engineer", title)
    title = re.sub(r"\bdevelopment\b", "developer", title)
    title = re.sub(r"\bfull[- ]stack\b", "fullstack", title)
    title = re.sub(r"\bartificial intelligence\b", "ai", title)
    tokens = " ".join(sorted(set(re.findall(r"[a-zà-ÿ+#]+", title))))
    return f"k:{name}|{tokens}|{region(location)}"


def known_keys(seen_ids) -> set:
    """Fuzzy keys for every "d:company|title|location" id already recorded."""
    keys = set()
    for item in seen_ids:
        if item.startswith("d:") and item.count("|") >= 2:
            company, rest = item[2:].split("|", 1)
            title, location = rest.rsplit("|", 1)
            keys.add(fuzzy_key(company, title, location))
    return keys


def parse_table(text: str) -> list:
    jobs, columns, company = [], None, ""
    for line in text.splitlines():
        line = line.strip()
        if not line.startswith("|"):
            columns = None
            continue
        cells = [c.strip() for c in re.split(r"(?<!\\)\|", line.strip("|"))]
        names = [clean(c).lower() for c in cells]
        if "company" in names and "location" in names:
            role = next((i for i, n in enumerate(names) if n in ("role", "position", "title")), None)
            columns = None if role is None else (
                names.index("company"), role, names.index("location"), len(cells)
            )
            company = ""
            continue
        if not columns or len(cells) != columns[3] or set(line) <= set("|-: "):
            continue
        name = clean(cells[columns[0]])
        company = company if name in ("↳", "") else name
        title, location = clean(cells[columns[1]]), clean(cells[columns[2]])
        # The company cell links to a homepage, so it is not an apply link.
        links = [
            a or b
            for i, cell in enumerate(cells) if i != columns[0]
            for a, b in URL_RE.findall(cell)
        ]
        links = [u for u in links if not re.search(r"\.(png|svg|jpe?g|gif)\b|shields\.io", u)]
        if not company or not links or CLOSED_RE.search(line):
            continue
        jobs.append({
            "company": company, "title": title, "location": location,
            "url": clean_url(links[-1]),
        })
    return jobs


def fetch(source: dict) -> list:
    repo, name = source["repo"], source["file"]
    if not REPO_RE.fullmatch(repo):
        raise ValueError(f"bad repo name {repo!r}")
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(
            ["git", "clone", "-q", "--depth", "1", "--",
             f"https://github.com/{repo}.git", f"{tmp}/r"],
            check=True, timeout=90, capture_output=True,
            env={**os.environ, "GIT_TERMINAL_PROMPT": "0"},
        )
        root = Path(tmp, "r").resolve()
        path = (root / name).resolve()
        if root not in path.parents:
            raise ValueError(f"bad file path {name!r}")
        return parse_table(path.read_text(encoding="utf-8", errors="replace"))


def collect() -> list:
    """Canadian in-profile roles from every list. A list that fails is skipped
    with a warning, so someone else's repo can never break the watcher."""
    if not LISTS_PATH.exists():
        return []
    out = {}
    sources = json.loads(LISTS_PATH.read_text(encoding="utf-8"))

    def attempt(source):
        try:
            return fetch(source)
        except Exception as e:  # noqa: BLE001 - optional source
            print(f"WARN: GitHub list {source.get('repo')} failed: {e}", file=sys.stderr)
            return []

    with ThreadPoolExecutor(max_workers=3) as pool:
        for source, jobs in zip(sources, pool.map(attempt, sources)):
            kept = [
                j for j in jobs
                if wanted_title(j["title"]) and region(j["location"]) < 2
            ]
            print(f"GitHub list {source.get('repo')}: {len(jobs)} open, {len(kept)} Canadian matches")
            for j in kept:
                j["id"] = f"r:{j['url']}"
                j["fuzzy"] = fuzzy_key(j["company"], j["title"], j["location"])
                out.setdefault(j["fuzzy"], j)
    return list(out.values())

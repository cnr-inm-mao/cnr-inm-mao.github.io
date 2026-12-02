"""MkDocs hook: render editorial news and selected GitHub releases from one source."""
from datetime import date
from html import escape
import json
import logging
import os
from pathlib import Path
import re
from urllib.request import Request, urlopen

import yaml

ROOT = Path(__file__).resolve().parents[1]
LOG = logging.getLogger("mkdocs.mao_news")
ENTRIES = []
TODAY = date.today()


def release_entries(source, refresh=False):
    """Keep the curated history, and discover stable major/minor releases at build time."""
    versions = {r["tag"]: dict(r) for r in source["releases"]}
    if refresh:
        url = f'https://api.github.com/repos/{source["repo"]}/releases?per_page=100'
        try:
            headers = {"Accept": "application/vnd.github+json", "User-Agent": "MAO-website"}
            # Use only the read-only workflow token if explicitly supplied.
            token = os.environ.get("MAO_NEWS_GITHUB_TOKEN")
            if token:
                headers["Authorization"] = f"Bearer {token}"
            with urlopen(Request(url, headers=headers), timeout=12) as response:
                releases = json.load(response)
            for release in releases:
                tag = release["tag_name"]
                if release["draft"] or release["prerelease"] or not release["published_at"]:
                    continue
                # Patch releases remain in GitHub; manually curate exceptions in YAML.
                if not re.fullmatch(r"v?\d+\.\d+(?:\.0)?", tag):
                    continue
                if any(v.removeprefix("v").split(".")[:2] ==
                       tag.removeprefix("v").split(".")[:2] and
                       len(v.removeprefix("v").split(".")) <= 2
                       for v in versions):
                    continue
                versions.setdefault(tag, {"tag": tag, "date": release["published_at"][:10]})
        except (OSError, ValueError, KeyError, TypeError) as exc:
            LOG.info("Using curated release history for %s (%s)", source["repo"], exc)
    return [
        {"date": r["date"], "category": "Software",
         "title": f'{source["name"]} {r["tag"]} released',
         "summary": r.get("summary", source["summary"]),
         "url": f'https://github.com/{source["repo"]}/releases/tag/{r["tag"]}',
         "link_label": "Release notes", "image": source["image"],
         "image_alt": f'{source["name"]} logo', "logo": True}
        for r in versions.values()
    ]


def load_news(refresh=False):
    with (ROOT / "data/news.yml").open(encoding="utf-8") as handle:
        data = yaml.safe_load(handle)
    items = list(data["news"])
    for source in data["release_sources"]:
        items.extend(release_entries(source, refresh))
    return sorted(items, key=lambda n: str(n["date"]), reverse=True)


def as_date(value):
    return date.fromisoformat(str(value))


def display_date(value):
    d = as_date(value)
    return f"{d.day} {d.strftime('%B %Y')}"


def href(value, prefix):
    value = str(value)
    return escape(prefix + value.lstrip("/") if value.startswith("/") else value, quote=True)


def upcoming(item):
    return "event_end" in item and as_date(item["event_end"]) >= TODAY


def card(item, prefix):
    text = lambda value: escape(str(value), quote=True)
    label = f'{display_date(item["date"])} · {text(item["category"])}'
    parts = ['<article class="news-item">']
    if item.get("image"):
        kind = " news-logo" if item.get("logo") else ""
        parts.append(f'<img class="news-image{kind}" src="{href(item["image"], prefix)}" '
                     f'alt="{text(item.get("image_alt", ""))}" loading="lazy">')
    parts.extend(['<div class="news-body">', f'<p class="news-meta">{label}</p>',
                  f'<h3>{text(item["title"])}</h3>', f'<p>{text(item["summary"])}</p>'])
    if item.get("deadline"):
        deadline = as_date(item["deadline"])
        status = "Abstract submission deadline" if deadline >= TODAY else "Abstract submission closed"
        parts.append(f'<p class="news-deadline">{status}: {display_date(deadline)}</p>')
    links = [f'<a href="{href(item["url"], prefix)}">{text(item.get("link_label", "Read more"))}</a>']
    if item.get("extra_url"):
        links.append(f'<a href="{href(item["extra_url"], prefix)}">{text(item["extra_label"])}</a>')
    parts.extend(['<p class="news-links">' + " · ".join(links) + "</p>", "</div>", "</article>"])
    return "\n".join(parts)


def render_list(items, prefix):
    return '<div class="news-list">\n' + "\n".join(card(n, prefix) for n in items) + "\n</div>"


def render_home(items):
    future = [n for n in items if upcoming(n)]
    latest = [n for n in items if not upcoming(n)][:5]
    blocks = []
    if future:
        blocks.extend(["## Upcoming Events", render_list(future, "")])
    blocks.extend(["## Latest News", render_list(latest, ""), "[View all news →](news/)"])
    return "\n\n".join(blocks)


def render_archive(items):
    blocks = []
    for year in sorted({str(n["date"])[:4] for n in items}, reverse=True):
        blocks.extend(["## " + year, render_list([n for n in items if str(n["date"])[:4] == year], "../")])
    return "\n\n".join(blocks)


def on_pre_build(config, **kwargs):
    global ENTRIES, TODAY
    TODAY = date.today()
    ENTRIES = load_news(refresh=os.environ.get("GITHUB_ACTIONS") == "true")


def on_page_markdown(markdown, page, config, files, **kwargs):
    if page.file.src_uri == "index.md":
        return markdown.replace("<!-- MAO_NEWS_HOME -->", render_home(ENTRIES))
    if page.file.src_uri == "news/index.md":
        return markdown.replace("<!-- MAO_NEWS_ARCHIVE -->", render_archive(ENTRIES))
    return markdown

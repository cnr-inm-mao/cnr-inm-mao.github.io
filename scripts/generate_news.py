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
         "link_label": "Release notes"}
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
    months = ("Jan", "Feb", "Mar", "Apr", "May", "Jun",
              "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")
    return f"{d.day:02d} {months[d.month - 1]} {d.year:04d}"


def href(value, prefix):
    value = str(value)
    return escape(prefix + value.lstrip("/") if value.startswith("/") else value, quote=True)


def upcoming(item):
    return "event_end" in item and as_date(item["event_end"]) >= TODAY


def news_item(item, prefix):
    """Render one compact, linked bullet without images or forced line breaks."""
    text = lambda value: escape(str(value), quote=True)
    if item.get("links"):
        links = [f'<a href="{href(link["url"], prefix)}">{text(link["label"])}</a>'
                 for link in item["links"]]
        title = text(item["title"]) + " (" + ", ".join(links) + ")"
    else:
        label = text(item.get("link_label", "Read more"))
        title = f'<a href="{href(item["url"], prefix)}" title="{label}">{text(item["title"])}</a>'
    news_date = str(item["date"])
    if re.fullmatch(r"\d{4}-\d{2}", news_date):
        # Align the month and year without inventing a day.
        formatted = "&nbsp;" * 3 + display_date(news_date + "-01")[3:]
        date_label = f'<time datetime="{news_date}" aria-label="{formatted.replace("&nbsp;", "").strip()}">{formatted}</time>'
    else:
        date_label = f'<time datetime="{as_date(news_date).isoformat()}">{display_date(news_date)}</time>'
    parts = [title]
    if item.get("event_start") and item.get("event_end"):
        start, end = as_date(item["event_start"]), as_date(item["event_end"])
        if start.year == end.year and start.month == end.month:
            period = f"{start.day:02d}–{display_date(end)}"
        else:
            period = f"{display_date(start)}–{display_date(end)}"
        parts.append(period)
    if item.get("deadline"):
        deadline = as_date(item["deadline"])
        status = "Abstract deadline" if deadline >= TODAY else "Abstract submission closed"
        parts.append(f"{status}: {display_date(deadline)}")
    if item.get("extra_url"):
        parts.append(f'<a href="{href(item["extra_url"], prefix)}">{text(item["extra_label"])}</a>')
    return (f'<li><span class="news-line"><span class="news-prefix">'
            f'<strong class="news-date">{date_label}</strong> '
            '<span aria-hidden="true">—</span></span>'
            '<span class="news-text">' + ' · '.join(parts) + '</span></span></li>')


def render_list(items, prefix):
    return '<ul class="news-list">\n' + "\n".join(news_item(n, prefix) for n in items) + "\n</ul>"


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

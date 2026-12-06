import html
import json
import re
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone, timedelta
from email.utils import parsedate_to_datetime
from pathlib import Path

NEPAL_TIME = timezone(timedelta(hours=5, minutes=45))
UTC_NOW = datetime.now(timezone.utc)
MAX_ARTICLE_AGE_DAYS = 30
MAX_RESULTS = 40

SEARCHES = [
    "psychology human behavior research",
    "philosophy paradox consciousness reality",
    "science mysterious discoveries",
    "human brain cognitive biases experiments",
    "physics quantum paradox universe",
    "self awareness identity free will",
    "scientific mysteries recent discoveries",
    "psychology surprising research findings",
]

KEYWORDS = [
    "paradox", "psychology", "consciousness", "brain",
    "human behavior", "human behaviour", "mystery", "science",
    "philosophy", "universe", "reality", "perception", "memory",
    "cognitive", "illusion", "experiment", "scientific", "curiosity",
    "identity", "self-awareness", "decision", "quantum", "free will",
    "existence", "behavior", "discovery", "research", "mind", "time"
]


def clean_text(value):
    value = html.unescape(value or "")
    value = re.sub(r"<[^>]+>", "", value)
    return re.sub(r"\s+", " ", value).strip()


def fetch_feed(query):
    params = urllib.parse.urlencode({
        "q": query + " when:30d",
        "hl": "en-US",
        "gl": "US",
        "ceid": "US:en"
    })
    url = "https://news.google.com/rss/search?" + params
    request = urllib.request.Request(
        url, headers={"User-Agent": "Mozilla/5.0 ParadoxesResearch/3.0"}
    )
    with urllib.request.urlopen(request, timeout=25) as response:
        return ET.fromstring(response.read())


def parse_date(value):
    if not value:
        return None
    try:
        result = parsedate_to_datetime(value)
        if result.tzinfo is None:
            result = result.replace(tzinfo=timezone.utc)
        return result.astimezone(timezone.utc)
    except (ValueError, TypeError, OverflowError):
        return None


def relevance_score(title, description):
    title_lower = title.lower()
    body = (title + " " + description).lower()
    score = 0
    for keyword in set(KEYWORDS):
        if keyword in body:
            score += 3 if keyword in title_lower else 1
    return score


def freshness_score(published):
    age = (UTC_NOW - published).total_seconds() / 86400
    if age < 0:
        return 0
    if age <= 2:
        return 30
    if age <= 7:
        return 25
    if age <= 14:
        return 18
    if age <= MAX_ARTICLE_AGE_DAYS:
        return 10
    return 0


def normalize_title(title):
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", "", title.lower())).strip()


def collect_results():
    results = {}
    for query in SEARCHES:
        print(f"Searching: {query}")
        try:
            root = fetch_feed(query)
            for item in root.findall(".//item"):
                title = clean_text(item.findtext("title"))
                link = (item.findtext("link") or "").strip()
                description = clean_text(item.findtext("description"))
                published = parse_date(item.findtext("pubDate"))
                if not title or not link or not published:
                    continue

                age = (UTC_NOW - published).total_seconds() / 86400
                if age < 0 or age > MAX_ARTICLE_AGE_DAYS:
                    continue

                relevance = relevance_score(title, description)
                if relevance < 2:
                    continue

                freshness = freshness_score(published)
                key = normalize_title(title)
                article = {
                    "title": title,
                    "link": link,
                    "description": description[:600],
                    "published_utc": published.isoformat(),
                    "age_days": round(age, 1),
                    "relevance_score": relevance,
                    "freshness_score": freshness,
                    "total_score": relevance + freshness
                }
                if key not in results or article["total_score"] > results[key]["total_score"]:
                    results[key] = article
        except Exception as exc:
            print(f"Search failed for {query!r}: {exc}")

    return sorted(
        results.values(),
        key=lambda x: (x["total_score"], x["published_utc"]),
        reverse=True
    )[:MAX_RESULTS]


def main():
    print("Starting Paradoxes research engine")
    articles = collect_results()
    now_local = datetime.now(NEPAL_TIME)
    date_label = now_local.strftime("%Y-%m-%d")
    Path("research").mkdir(exist_ok=True)

    md_path = Path("research") / f"topics_{date_label}.md"
    json_path = Path("research") / f"topics_{date_label}.json"

    lines = [
        f"# Paradoxes Research Report — {date_label}", "",
        f"- Unique recent articles selected: {len(articles)}",
        f"- Maximum article age: {MAX_ARTICLE_AGE_DAYS} days", "",
        "> These are research leads, not verified viral trends. "
        "Verify original sources and claims before scripting.", ""
    ]

    for index, item in enumerate(articles, 1):
        lines.extend([
            f"## {index}. {item['title']}",
            f"- Total score: {item['total_score']}",
            f"- Relevance: {item['relevance_score']}",
            f"- Freshness: {item['freshness_score']}",
            f"- Published (UTC): {item['published_utc']}",
            f"- Age: {item['age_days']} days",
            f"- Source: {item['link']}",
            f"- Summary: {item['description'] or 'No summary available'}", ""
        ])

    if not articles:
        lines.append("No recent matching articles were collected.")

    md_path.write_text("\n".join(lines), encoding="utf-8")
    json_path.write_text(json.dumps(articles, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Saved {md_path} and {json_path}")
    print(f"Selected {len(articles)} research leads")


if __name__ == "__main__":
    main()

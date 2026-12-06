
import re
import urllib.request
import xml.etree.ElementTree as ET

from pathlib import Path
from datetime import datetime, timezone, timedelta
from collections import Counter
from html import unescape

ROOT = Path(__file__).resolve().parent
OUTPUT_DIR = ROOT / "research" / "competitors"

CHANNELS = {
    "Aperture": "@ApertureThinking",
    "Pursuit of Wonder": "@PursuitofWonder",
    "Vsauce": "@Vsauce",
    "Veritasium": "@veritasium",
    "Kurzgesagt": "@kurzgesagt",
    "Big Think": "@bigthink",
}

ATOM = "{http://www.w3.org/2005/Atom}"
YT = "{http://www.youtube.com/xml/schemas/2015}"


def fetch_url(url):
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 ParadoxesResearchBot/1.0"
        }
    )

    with urllib.request.urlopen(request, timeout=25) as response:
        return response.read()


def get_channel_id(handle):
    url = f"https://www.youtube.com/{handle}"
    page = fetch_url(url).decode("utf-8", errors="replace")

    patterns = [
        r"feeds/videos\.xml\?channel_id=([A-Za-z0-9_-]+)",
        r'"channelId"\s*:\s*"(UC[A-Za-z0-9_-]+)"',
        r'"externalId"\s*:\s*"(UC[A-Za-z0-9_-]+)"',
        r"/channel/(UC[A-Za-z0-9_-]+)"
    ]

    for pattern in patterns:
        match = re.search(pattern, page)

        if match:
            return match.group(1)

    raise ValueError(
        f"Could not find channel ID for {handle}"
    )


def get_latest_uploads(channel_id):
    feed_url = (
        "https://www.youtube.com/feeds/videos.xml"
        f"?channel_id={channel_id}"
    )

    xml_data = fetch_url(feed_url)
    root = ET.fromstring(xml_data)

    videos = []

    for entry in root.findall(f"{ATOM}entry"):
        title = entry.findtext(f"{ATOM}title", default="Untitled")
        published = entry.findtext(
            f"{ATOM}published", default=""
        )

        link_element = entry.find(f"{ATOM}link")

        link = (
            link_element.attrib.get("href", "")
            if link_element is not None else ""
        )

        video_id = entry.findtext(
            f"{YT}videoId", default=""
        )

        videos.append({
            "title": title,
            "published": published,
            "link": link,
            "video_id": video_id
        })

    return videos


def classify_topic(title):
    text = title.lower()

    categories = {
        "Psychology": [
            "psychology", "brain", "mind", "memory",
            "behavior", "behaviour", "personality",
            "emotion", "consciousness", "fear"
        ],
        "Science": [
            "science", "quantum", "physics", "energy",
            "universe", "space", "biology", "technology"
        ],
        "Philosophy": [
            "philosophy", "existence", "reality",
            "meaning", "truth", "free will", "paradox"
        ],
        "Mystery": [
            "mystery", "strange", "unknown", "secret",
            "hidden", "unexplained", "discovery"
        ]
    }

    matches = []

    for category, keywords in categories.items():
        if any(keyword in text for keyword in keywords):
            matches.append(category)

    return matches if matches else ["General"]


def analyze_channel(name, handle):
    print(f"Checking {name}...")

    channel_id = get_channel_id(handle)
    videos = get_latest_uploads(channel_id)

    now = datetime.now(timezone.utc)
    recent_count = 0
    topic_counts = Counter()

    for video in videos:
        try:
            published = datetime.fromisoformat(
                video["published"].replace("Z", "+00:00")
            )

            if now - published <= timedelta(days=30):
                recent_count += 1

        except (ValueError, TypeError):
            pass

        video["categories"] = classify_topic(
            video["title"]
        )

        for category in video["categories"]:
            topic_counts[category] += 1

    return {
        "name": name,
        "handle": handle,
        "channel_id": channel_id,
        "videos": videos,
        "recent_count": recent_count,
        "topics": topic_counts
    }


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    results = []
    errors = []

    for name, handle in CHANNELS.items():
        try:
            result = analyze_channel(name, handle)
            results.append(result)

        except Exception as error:
            print(f"Could not analyze {name}: {error}")
            errors.append((name, str(error)))

    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    report_file = (
        OUTPUT_DIR / f"competitor_report_{today}.md"
    )

    report = [
        f"# Paradoxes Competitor Analysis — {today}",
        "",
        f"- Channels configured: {len(CHANNELS)}",
        f"- Channels successfully analyzed: {len(results)}",
        "- Data source: Public YouTube channel feeds",
        "- Recent activity window: 30 days",
        "",
        "## Competitor Overview",
        "",
        "| Channel | Recent uploads (30 days) | Videos retrieved |",
        "|---|---:|---:|"
    ]

    for channel in results:
        report.append(
            f"| {channel['name']} | "
            f"{channel['recent_count']} | "
            f"{len(channel['videos'])} |"
        )

    report.extend([
        "",
        "## Channel Details",
        ""
    ])

    for channel in results:
        report.extend([
            f"### {channel['name']}",
            f"- Channel: https://www.youtube.com/{channel['handle']}",
            f"- Channel ID: `{channel['channel_id']}`",
            f"- Uploads detected in last 30 days: "
            f"{channel['recent_count']}",
            "",
            "**Recent video topics:**",
            ""
        ])

        for category, count in channel["topics"].most_common():
            report.append(f"- {category}: {count}")

        report.extend([
            "",
            "**Latest videos:**",
            ""
        ])

        for video in channel["videos"]:
            report.append(
                f"- [{video['title']}]({video['link']}) "
                f"— {video['published']}"
            )

        report.append("")

    combined_topics = Counter()

    for channel in results:
        combined_topics.update(channel["topics"])

    report.extend([
        "## Topics Across Competitor Channels",
        ""
    ])

    for category, count in combined_topics.most_common():
        report.append(f"- **{category}:** {count} mentions")

    report.extend([
        "",
        "## Channels With Errors",
        ""
    ])

    if errors:
        for name, error in errors:
            report.append(f"- {name}: {error}")
    else:
        report.append("All configured channels were analyzed successfully.")

    report.extend([
        "",
        "## Limitations",
        "",
        "- Public feeds provide only a limited number of recent uploads.",
        "- Upload counts are not the same as views or engagement.",
        "- This report does not establish viral potential.",
        "- Historical comparisons require storing data across runs.",
        "- YouTube may temporarily restrict or change feed access.",
        "",
        "Use these findings for research inspiration, not content copying.",
        ""
    ])

    report_file.write_text(
        "\n".join(report),
        encoding="utf-8"
    )

    print("\nCompetitor analysis completed.")
    print(f"Successful channels: {len(results)}")
    print(f"Report: {report_file}")


if __name__ == "__main__":
    main()

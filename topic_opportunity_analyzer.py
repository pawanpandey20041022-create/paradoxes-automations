
import re
from pathlib import Path
from datetime import datetime, timezone
from collections import Counter

ROOT = Path(__file__).resolve().parent

VALIDATED_DIR = ROOT / "research" / "validated"
COMPETITOR_DIR = ROOT / "research" / "competitors"
OUTPUT_DIR = ROOT / "output"

STOPWORDS = {
    "the", "and", "for", "with", "that", "this", "from",
    "into", "about", "could", "would", "should", "their",
    "there", "they", "them", "what", "when", "where",
    "which", "while", "after", "before", "have", "has",
    "been", "being", "were", "was", "are", "how", "why",
    "who", "your", "you", "our", "its", "not", "but",
    "can", "may", "might", "more", "most", "some",
    "many", "new", "one", "two", "all", "over",
    "under", "through", "between", "without", "their",
    "reveals", "discovered", "discovery", "explained",
    "explains", "exploring", "explore"
}


def latest_markdown(folder, prefix):
    files = list(folder.glob(f"{prefix}*.md"))

    if not files:
        raise FileNotFoundError(
            f"No {prefix} report found in {folder}"
        )

    return max(files, key=lambda p: p.stat().st_mtime)


def extract_keywords(text):
    words = re.findall(
        r"[a-zA-Z][a-zA-Z0-9-]{2,}",
        text.lower()
    )

    return {
        word for word in words
        if word not in STOPWORDS
    }


def load_validated_topics(file_path):
    content = file_path.read_text(
        encoding="utf-8",
        errors="replace"
    )

    topics = []
    sections = re.split(r"(?m)^###\s+", content)

    for section in sections[1:]:
        lines = section.strip().splitlines()

        if not lines:
            continue

        heading = lines[0].strip()

        # Only accept numbered recommended topics.
        if not re.match(r"^\d+[\.)]\s+", heading):
            continue

        title = re.sub(
            r"^\d+[\.)]\s+",
            "",
            heading
        )

        score_match = re.search(
            r"(?im)^\s*-\s*Validation score:\s*"
            r"(\d+(?:\.\d+)?)",
            section
        )

        category_match = re.search(
            r"(?im)^\s*-\s*Category:\s*(.+)$",
            section
        )

        reason_match = re.search(
            r"(?im)^\s*-\s*Reason:\s*(.+)$",
            section
        )

        score = (
            float(score_match.group(1))
            if score_match else 0
        )

        category = (
            category_match.group(1).strip()
            if category_match else "Unclassified"
        )

        reason = (
            reason_match.group(1).strip()
            if reason_match else "Selected by topic validator"
        )

        topics.append({
            "title": title,
            "validation_score": score,
            "category": category,
            "reason": reason,
            "keywords": extract_keywords(title)
        })

    if not topics:
        raise ValueError(
            "No numbered recommended topics found "
            "in the validated report."
        )

    return topics


def load_competitor_videos(file_path):
    content = file_path.read_text(
        encoding="utf-8",
        errors="replace"
    )

    videos = []
    current_channel = "Unknown"

    for line in content.splitlines():

        heading = re.match(
            r"^###\s+(.+)$",
            line
        )

        if heading:
            current_channel = heading.group(1).strip()
            continue

        # Match report entries such as:
        # - [Video title](https://...) — date
        video_match = re.match(
            r"^\s*-\s+\[(.+?)\]\((https?://[^)]+)\)",
            line
        )

        if video_match:
            title = video_match.group(1).strip()
            url = video_match.group(2).strip()

            videos.append({
                "title": title,
                "url": url,
                "channel": current_channel,
                "keywords": extract_keywords(title)
            })

    return videos


def analyze_opportunities(topics, videos):
    results = []

    for topic in topics:

        matches = []
        matching_channels = set()

        for video in videos:
            overlap = (
                topic["keywords"]
                & video["keywords"]
            )

            # Require at least two shared keywords to reduce
            # accidental matches from generic words.
            if len(overlap) >= 2:
                matches.append({
                    "title": video["title"],
                    "url": video["url"],
                    "channel": video["channel"],
                    "overlap": sorted(overlap)
                })

                matching_channels.add(video["channel"])

        channel_count = len(matching_channels)
        video_count = len(matches)

        # Competitor activity is a limited supporting signal.
        # It does not mean a topic is popular or viral.
        activity_bonus = min(
            20,
            channel_count * 5 + min(video_count, 5)
        )

        opportunity_score = min(
            100,
            round(
                topic["validation_score"] + activity_bonus,
                1
            )
        )

        reasons = [
            topic["reason"]
        ]

        if channel_count:
            reasons.append(
                f"Similar subjects found across "
                f"{channel_count} competitor channel(s)"
            )
        else:
            reasons.append(
                "No close competitor-title matches found"
            )

        if video_count >= 2:
            reasons.append(
                "Multiple related competitor uploads detected"
            )

        results.append({
            **topic,
            "competitor_videos": matches,
            "competitor_channels": channel_count,
            "competitor_video_count": video_count,
            "activity_bonus": activity_bonus,
            "opportunity_score": opportunity_score,
            "opportunity_reasons": reasons
        })

    results.sort(
        key=lambda x: x["opportunity_score"],
        reverse=True
    )

    return results


def build_report(results, validated_file, competitor_file):
    today = datetime.now(timezone.utc).strftime(
        "%Y-%m-%d"
    )

    report = [
        f"# Paradoxes Topic Opportunity Report — {today}",
        "",
        f"- Validated topics source: `{validated_file.name}`",
        f"- Competitor report source: `{competitor_file.name}`",
        f"- Topics evaluated: {len(results)}",
        "",
        "Scores combine editorial relevance with limited competitor-title overlap.",
        "They are not predictions of views, search demand, or virality.",
        "",
        "## Ranked Video Opportunities",
        ""
    ]

    for index, item in enumerate(results, 1):

        report.extend([
            f"### {index}. {item['title']}",
            "",
            f"- **Opportunity score:** {item['opportunity_score']}/100",
            f"- Validation score: {item['validation_score']}/100",
            f"- Competitor activity bonus: +{item['activity_bonus']}",
            f"- Category: {item['category']}",
            f"- Related competitor videos: {item['competitor_video_count']}",
            f"- Related competitor channels: {item['competitor_channels']}",
            "",
            "**Why this topic was ranked:**"
        ])

        for reason in item["opportunity_reasons"]:
            report.append(f"- {reason}")

        if item["competitor_videos"]:
            report.extend([
                "",
                "**Related competitor uploads:**"
            ])

            for video in item["competitor_videos"][:5]:
                report.append(
                    f"- [{video['title']}]({video['url']}) "
                    f"— {video['channel']} "
                    f"(shared terms: {', '.join(video['overlap'])})"
                )

        report.append("")

    report.extend([
        "## Recommended Next Actions",
        "",
        "1. Investigate the highest-ranked topics.",
        "2. Read the original research articles.",
        "3. Check whether the underlying claims are accurate.",
        "4. Look for a unique angle that competitors have not covered.",
        "5. Only then approve a topic for script generation.",
        "",
        "## Important Limitations",
        "",
        "- Competitor matching uses video titles, not full video transcripts.",
        "- Similar words do not prove that two videos cover the same idea.",
        "- Public feeds do not provide reliable view velocity or engagement.",
        "- Competitor activity is not proof of audience demand.",
        "- This system does not automatically approve topics for publication.",
        ""
    ])

    return "\n".join(report)


def main():
    print("Starting Paradoxes Topic Opportunity Analyzer...")

    validated_file = latest_markdown(
        VALIDATED_DIR,
        "validated_topics_"
    )

    competitor_file = latest_markdown(
        COMPETITOR_DIR,
        "competitor_report_"
    )

    topics = load_validated_topics(validated_file)
    videos = load_competitor_videos(competitor_file)

    print(f"Validated topics loaded: {len(topics)}")
    print(f"Competitor videos loaded: {len(videos)}")

    results = analyze_opportunities(
        topics,
        videos
    )

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    today = datetime.now(timezone.utc).strftime(
        "%Y-%m-%d"
    )

    output_file = (
        OUTPUT_DIR
        / f"topic_opportunities_{today}.md"
    )

    report = build_report(
        results,
        validated_file,
        competitor_file
    )

    output_file.write_text(
        report,
        encoding="utf-8"
    )

    print("\nTopic opportunity analysis completed.")
    print(f"Topics evaluated: {len(results)}")
    print(f"Report saved: {output_file}")

    print("\nTop opportunities:")

    for item in results[:5]:
        print(
            f"- {item['title']} "
            f"({item['opportunity_score']}/100)"
        )


if __name__ == "__main__":
    main()

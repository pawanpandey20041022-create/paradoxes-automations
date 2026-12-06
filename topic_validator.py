
#!/usr/bin/env python3

from pathlib import Path
from datetime import datetime
import re

ROOT = Path(__file__).resolve().parent
RESEARCH_DIR = ROOT / "research"
OUTPUT_DIR = RESEARCH_DIR / "validated"

# Main content categories for the Paradoxes channel
TOPIC_GROUPS = {
    "Psychology & Human Behaviour": [
        "psychology", "human behavior", "human behaviour",
        "brain", "mind", "memory", "belief", "decision",
        "emotion", "personality", "consciousness",
        "self-awareness", "perception", "cognitive",
        "anxiety", "fear", "bias", "relationship",
        "social behaviour", "social behavior"
    ],

    "Science & Universe": [
        "quantum", "physics", "universe", "space",
        "cosmos", "dark matter", "dark energy",
        "black hole", "time", "energy", "superconduct",
        "astronomy", "molecule", "evolution", "biology"
    ],

    "Mysteries & Discoveries": [
        "mystery", "mysterious", "discovery",
        "ancient", "hidden", "lost", "shipwreck",
        "pyramid", "archaeology", "archaeological",
        "unknown", "strange", "unexplained",
        "secret", "historic", "history"
    ],

    "Philosophy & Paradoxes": [
        "paradox", "philosophy", "existence",
        "reality", "identity", "free will",
        "meaning", "truth", "infinite"
    ]
}

LOW_FIT_TERMS = [
    "degree program", "master's degree",
    "job opening", "career advice",
    "shopping", "coupon", "real estate listing",
    "celebrity gossip"
]

CURIOSITY_TERMS = [
    "why", "how", "mystery", "secret",
    "strange", "could", "reveals", "discovered",
    "surprising", "unexpected", "unknown",
    "impossible", "hidden", "danger",
    "believe", "illusion"
]


def find_latest_report():
    files = [
        p for p in RESEARCH_DIR.glob("*.md")
        if p.is_file()
    ]

    if not files:
        raise FileNotFoundError(
            "No research report found. Run research.py first."
        )

    return max(files, key=lambda p: p.stat().st_mtime)


def parse_articles(content):
    sections = re.split(r"(?m)^##\s+", content)
    articles = []

    for section in sections[1:]:
        lines = section.strip().splitlines()

        if not lines:
            continue

        heading = lines[0].strip()

        if not re.match(r"^\d+[\.)]\s+", heading):
            continue

        title = re.sub(r"^\d+[\.)]\s+", "", heading)
        body = "\n".join(lines[1:]).strip()

        articles.append({
            "title": title,
            "body": body
        })

    return articles


def extract_number(text, label):
    pattern = (
        rf"(?im)^\s*[-*]?\s*{re.escape(label)}"
        rf"\s*:\s*(\d+(?:\.\d+)?)"
    )

    match = re.search(pattern, text)

    return float(match.group(1)) if match else 0


def extract_url(text):
    match = re.search(r"https?://[^\s)\]]+", text)

    return match.group(0).rstrip(".,") if match else ""


def evaluate_article(article):
    title = article["title"]
    body = article["body"]

    combined = f"{title} {body}".lower()

    matched_categories = []
    relevance_points = 0

    for category, keywords in TOPIC_GROUPS.items():
        matches = [
            keyword for keyword in keywords
            if keyword in combined
        ]

        if matches:
            matched_categories.append(category)
            relevance_points += min(8, len(matches) * 2)

    curiosity_matches = [
        word for word in CURIOSITY_TERMS
        if word in title.lower()
    ]

    curiosity_points = min(
        10, len(curiosity_matches) * 2
    )

    original_relevance = extract_number(
        body, "Relevance"
    )

    freshness = extract_number(
        body, "Freshness"
    )

    low_fit_matches = [
        word for word in LOW_FIT_TERMS
        if word in combined
    ]

    penalty = min(12, len(low_fit_matches) * 6)

    score = (
        min(30, relevance_points)
        + curiosity_points
        + min(20, original_relevance * 2)
        + min(20, freshness / 1.5)
        - penalty
    )

    score = round(max(0, min(100, score)), 1)

    reasons = []

    if matched_categories:
        reasons.append(
            "Relevant to " + ", ".join(matched_categories)
        )

    if curiosity_matches:
        reasons.append("Interesting, curiosity-driven headline")

    if freshness:
        reasons.append("Recent research finding")

    if low_fit_matches:
        reasons.append(
            "Possible unrelated content: "
            + ", ".join(low_fit_matches)
        )

    if not reasons:
        reasons.append("Weak channel relevance")

    eligible = bool(matched_categories)

    return {
        "title": title,
        "body": body,
        "score": score,
        "categories": matched_categories,
        "reasons": reasons,
        "url": extract_url(body),
        "eligible": eligible
    }


def main():

    source = find_latest_report()

    content = source.read_text(
        encoding="utf-8",
        errors="replace"
    )

    articles = parse_articles(content)

    if not articles:
        raise ValueError(
            "No numbered article sections found. "
            "Check the research report format."
        )

    evaluated = [
        evaluate_article(article)
        for article in articles
    ]

    evaluated.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    selected = [
        item for item in evaluated
        if item["eligible"]
    ][:10]

    rejected = [
        item for item in evaluated
        if not item["eligible"]
    ]

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    today = datetime.now().strftime("%Y-%m-%d")

    output_file = (
        OUTPUT_DIR
        / f"validated_topics_{today}.md"
    )

    report = [
        f"# Paradoxes Validated Topics — {today}",
        "",
        f"- Original report: {source.name}",
        f"- Articles analyzed: {len(articles)}",
        f"- Recommended topics: {len(selected)}",
        "",
        "Scores indicate editorial relevance, not guaranteed virality.",
        "",
        "## Recommended Topics",
        ""
    ]

    if not selected:
        report.append(
            "No topics passed the relevance filter. "
            "Review the original research report."
        )

    for index, item in enumerate(selected, 1):

        report.extend([
            f"### {index}. {item['title']}",
            f"- Validation score: {item['score']}/100",
            f"- Category: {', '.join(item['categories'])}",
            f"- Reason: {'; '.join(item['reasons'])}"
        ])

        if item["url"]:
            report.append(
                f"- Source: {item['url']}"
            )

        report.append("")

    report.extend([
        "## Filtered Topics",
        ""
    ])

    for item in rejected[:15]:
        report.append(
            f"- {item['title']} — {item['score']}/100"
        )

    report.extend([
        "",
        "## Important",
        "",
        "This system evaluates relevance, freshness, "
        "and headline curiosity.",
        "It does not measure actual YouTube search demand "
        "or competitor view velocity.",
        "Verify original research before creating videos.",
        ""
    ])

    output_file.write_text(
        "\n".join(report),
        encoding="utf-8"
    )

    print("Topic validation completed.")
    print(f"Articles analyzed: {len(articles)}")
    print(f"Recommended topics: {len(selected)}")
    print(f"Report saved: {output_file}")


if __name__ == "__main__":
    main()

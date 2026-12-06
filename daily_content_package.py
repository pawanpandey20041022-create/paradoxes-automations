
from pathlib import Path
from datetime import datetime, timezone
import re

ROOT = Path(__file__).resolve().parent
RESEARCH = ROOT / "research"
OUTPUT = ROOT / "output"


def latest_file(folder, pattern):
    files = list(folder.glob(pattern))
    return max(files, key=lambda p: p.stat().st_mtime) if files else None


def read_file(path):
    return path.read_text(encoding="utf-8") if path else ""


def extract_topics(report):
    topics = []
    headings = re.findall(
        r"^#{2,4}\s+\d+[.)]\s+(.+)$",
        report,
        flags=re.MULTILINE
    )

    for heading in headings:
        heading = re.sub(r"\s+", " ", heading).strip()
        if heading and heading not in topics:
            topics.append(heading)

    return topics


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)

    opportunity_file = latest_file(
        OUTPUT, "topic_opportunities_*.md"
    )

    validated_file = latest_file(
        RESEARCH / "validated", "validated_topics_*.md"
    )

    research_file = latest_file(
        RESEARCH, "topics_*.md"
    )

    competitor_file = latest_file(
        RESEARCH / "competitors", "competitor_report_*.md"
    )

    opportunity = read_file(opportunity_file)
    validated = read_file(validated_file)
    research = read_file(research_file)
    competitors = read_file(competitor_file)

    if not opportunity and not validated and not research:
        raise FileNotFoundError(
            "No research reports found. Run the research workflow first."
        )

    topics = extract_topics(opportunity)
    if not topics:
        topics = extract_topics(validated)

    selected_topic = (
        topics[0] if topics else
        "Select the strongest relevant topic from the research reports."
    )

    date = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    notebooklm = f"""# PARADOXES — NOTEBOOKLM RESEARCH SOURCE

Date: {date}

## Main video topic
{selected_topic}

## Research and supporting material

Use the following reports as research material.
Do not treat every claim as verified. Check original sources.

### Topic opportunity report
{opportunity}

### Validated topics
{validated}

### Original research report
{research}

### Competitor research
{competitors}

## Instructions for NotebookLM

Create a clear, engaging, research-based Video Overview
about the main video topic.

Explain the important concepts, evidence, examples,
and unanswered questions.

Prioritize reliable evidence. Distinguish established facts
from theories and speculation.

Do not invent statistics, studies, quotations, or sources.
Avoid copying competitor videos or article wording.

The intended audience is curious viewers interested in
psychology, philosophy, science, mysteries, and paradoxes.
"""

    claude = f"""# CLAUDE — PARADOXES VIDEO PRODUCTION BRIEF

Date: {date}

You are the lead documentary writer and creative director
for the YouTube channel "paradoxes".

MAIN TOPIC:
{selected_topic}

Using the research package below, create:

1. ONE original 8–10 minute documentary-style YouTube script.
2. TWO original 45–60 second Shorts scripts.
3. Three title options for each video.
4. A recommended title and YouTube description.
5. Relevant search tags.
6. Thumbnail concepts and thumbnail text.
7. Scene-by-scene visual directions.
8. Narration-ready text and on-screen captions.
9. Reliable source links supporting factual claims.

STYLE:
- Strong opening hooks.
- Clear, simple explanations.
- Interesting storytelling.
- Thought-provoking examples.
- Natural transitions.
- Meaningful conclusions.

QUALITY RULES:
- Never copy competitor scripts or articles.
- Do not invent facts, studies, statistics, or quotations.
- Verify important claims using original sources.
- Separate scientific evidence from speculation.
- Avoid repetitive AI-style writing.
- Suggest visuals that can legally be created or licensed.

RESEARCH PACKAGE:

{notebooklm}

Return the complete package in organized Markdown.
"""

    (OUTPUT / f"notebooklm_source_{date}.md").write_text(
        notebooklm, encoding="utf-8"
    )

    (OUTPUT / f"claude_brief_{date}.md").write_text(
        claude, encoding="utf-8"
    )

    summary = f"""# Paradoxes Daily Content Package

Date: {date}

## Selected topic
{selected_topic}

## Generated files
- notebooklm_source_{date}.md
- claude_brief_{date}.md

These files are prepared for use in Claude and NotebookLM.
They do not automatically submit content to those services.
"""

    (OUTPUT / f"daily_package_{date}.md").write_text(
        summary, encoding="utf-8"
    )

    print("Daily content package created successfully.")
    print(f"Selected topic: {selected_topic}")


if __name__ == "__main__":
    main()

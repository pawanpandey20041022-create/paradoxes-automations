import json
import re
from datetime import datetime, timezone, timedelta
from pathlib import Path

NEPAL_TIME = timezone(timedelta(hours=5, minutes=45))


def content_angle(title, description):
    text = (title + " " + description).lower()
    if any(x in text for x in ("paradox", "contradiction")):
        return "Reveal the contradiction, explain both sides, then show why it matters."
    if any(x in text for x in ("psychology", "brain", "behavior", "behaviour", "mind")):
        return "Connect the finding to a familiar everyday human experience."
    if any(x in text for x in ("quantum", "physics", "universe", "space")):
        return "Explain the scientific idea in plain English and distinguish evidence from speculation."
    if any(x in text for x in ("consciousness", "identity", "free will")):
        return "Explore the philosophical question while presenting competing explanations."
    return "Explain the mystery, the evidence, and the unanswered question."


def make_title_ideas(title):
    clean = re.sub(r"\s+", " ", title).strip().rstrip(".")
    return [
        f"The Strange Question Behind {clean}",
        f"What {clean} Reveals About Reality",
        f"Why {clean} Is More Interesting Than It Seems"
    ]


def make_hook(title):
    return (
        f"What if the idea behind '{title}' is not as simple as it first appears? "
        "Let's examine the evidence, the surprising explanation, and what remains unknown."
    )


def make_outline(title, angle):
    return [
        "Opening: introduce a relatable question or surprising contradiction.",
        f"Context: explain the topic in simple language — {title}.",
        "Evidence: examine the strongest original research or primary sources.",
        "Different perspectives: explain competing interpretations and limitations.",
        f"Main insight: {angle}",
        "Conclusion: give viewers one thoughtful question to consider."
    ]


def main():
    date_label = datetime.now(NEPAL_TIME).strftime("%Y-%m-%d")
    source = Path("research") / f"topics_{date_label}.json"
    Path("output").mkdir(exist_ok=True)
    out = Path("output") / f"content_plan_{date_label}.md"

    if not source.exists():
        raise SystemExit(f"Research JSON not found: {source}. Run research.py first.")

    articles = json.loads(source.read_text(encoding="utf-8"))
    lines = [
        f"# Paradoxes Content Planning — {date_label}", "",
        "> Draft planning suggestions only. Fact-check and write an original script before production.", ""
    ]

    for i, article in enumerate(articles[:10], 1):
        title = article["title"]
        angle = content_angle(title, article.get("description", ""))
        lines.extend([
            f"## Opportunity {i}: {title}",
            f"- Research source: {article['link']}",
            f"- Research score: {article['total_score']}",
            f"- Suggested angle: {angle}",
            "- Title ideas:"
        ])
        for idea in make_title_ideas(title):
            lines.append(f"  - {idea}")
        lines.extend([
            "- Opening hook:",
            f"  > {make_hook(title)}",
            "- Long-video outline:"
        ])
        for step, point in enumerate(make_outline(title, angle), 1):
            lines.append(f"  {step}. {point}")
        lines.extend([
            "- Shorts concept:",
            f"  > Present one surprising fact or question related to '{title}', "
            "explain it in one clear idea, then end with a question.",
            ""
        ])

    if not articles:
        lines.append("No topics available today. Run research again later.")

    out.write_text("\n".join(lines), encoding="utf-8")
    print(f"Content plan saved: {out}")


if __name__ == "__main__":
    main()


from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parent
OUTPUT_DIR = ROOT / "output"

def latest_opportunity_report():
    reports = list(OUTPUT_DIR.glob("topic_opportunities_*.md"))

    if not reports:
        raise FileNotFoundError(
            "No topic opportunity report found. "
            "Run the research workflow first."
        )

    return max(reports, key=lambda p: p.stat().st_mtime)

def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    report_path = latest_opportunity_report()
    research = report_path.read_text(encoding="utf-8")

    prompt = f"""# PARADOXES — CLAUDE CONTENT CREATION BRIEF

You are the lead researcher, documentary writer, and creative
director for the YouTube channel "paradoxes".

CHANNEL TOPICS:
- Psychology and human behaviour
- Philosophy and paradoxes
- Science and the universe
- Mysteries and unusual discoveries
- Consciousness and human self-awareness

YOUR TASK:

Study the research and topic opportunities below carefully.

Choose the strongest topic based on:
- Relevance to the channel
- Genuine curiosity and audience interest
- Original storytelling potential
- Scientific or factual credibility
- Potential to create a compelling visual story

Create the following content package:

1. ONE original long-form YouTube video script.
   Target duration: 8–10 minutes.
   Include a powerful opening hook, storytelling,
   clear explanations, examples, transitions,
   a satisfying conclusion, and a natural call to action.

2. TWO original YouTube Shorts scripts.
   Target duration: 45–60 seconds each.
   Each must have a different hook and angle.

3. For every video, provide:
   - Three title options
   - One recommended title
   - A compelling description
   - Relevant search tags
   - Thumbnail concept and thumbnail text
   - Scene-by-scene visual instructions
   - Narration-ready script
   - Suggested captions and on-screen text

QUALITY RULES:
- Write original scripts. Never copy articles or competitor scripts.
- Do not invent facts, studies, quotations, or statistics.
- Clearly distinguish verified facts from theories.
- Use reliable sources and include source links for factual claims.
- Avoid generic AI-style introductions and repetitive conclusions.
- Make the content engaging, thoughtful, and suitable for
  the "paradoxes" channel.
- Do not use copyrighted footage or music without permission.

RESEARCH AND TOPIC OPPORTUNITIES:

{research}

END OF BRIEF.

Return the complete content package in clearly organized Markdown.
"""

    date = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    output_file = OUTPUT_DIR / f"claude_content_prompt_{date}.md"
    output_file.write_text(prompt, encoding="utf-8")

    print(f"Claude content prompt created: {output_file}")

if __name__ == "__main__":
    main()

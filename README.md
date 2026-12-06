# Paradoxes Automation

A free-first, GitHub Actions-based research and content-planning foundation for the YouTube channel **paradoxes**.

## What this package does

- Runs automatically at 8:00 AM and 4:00 PM Nepal time (UTC 02:15 and 10:15).
- Collects recent Google News RSS research leads in psychology, philosophy, science, human behaviour, consciousness, mysteries and paradoxes.
- Filters old/undated results, removes duplicate headlines, and scores relevance and freshness.
- Creates a Markdown research report and a structured JSON file.
- Builds a content-planning package with suggested angles, title ideas, hooks, long-video outlines and Shorts concepts.
- Uploads reports as GitHub Actions artifacts (7-day retention).

## Important limitations

This is a working research and planning system, **not a complete AI video factory**. It does not currently:
- call Claude, Gemini, NotebookLM or another paid AI API;
- create AI narration or original video footage;
- render final MP4 files;
- upload videos to YouTube;
- read private YouTube Analytics or competitor channel analytics.

Those capabilities require separate services, credentials, OAuth authorization, and additional implementation. Never put API keys or OAuth tokens directly in source code.

## Install on GitHub

1. Create/open your public GitHub repository named `paradoxes-automation`.
2. Download and extract this ZIP on your computer.
3. Upload the **contents inside** the extracted `paradoxes-automation` folder to the repository root (not an extra nested folder).
4. Commit the files to the `main` branch.
5. Open **Actions**, select **Paradoxes Daily Research**, and click **Run workflow** to test it.
6. Open the completed run and download the `paradoxes-research-...` artifact.

## Schedule

GitHub Actions cron uses UTC:
- `15 2 * * *` = 8:00 AM Nepal time.
- `15 10 * * *` = 4:00 PM Nepal time.

Scheduled runs can be delayed by GitHub. Public repositories generally have free standard Actions usage, subject to GitHub's current limits and policies.

## Repository structure

```text
.github/workflows/daily.yml  Scheduled workflow
src/research.py              Research collector and scoring
src/planner.py               Content idea and outline planner
templates/                   Reusable planning templates
research/                    Generated reports (artifact output)
output/                      Generated content plans (artifact output)
config.example.json          Non-secret configuration
requirements.txt             Python dependencies (none required)
```

## Local test (optional)

Requires Python 3.10+:

```bash
python src/research.py
python src/planner.py
```

The scripts use Python's standard library only.

## Safety and quality

- Research results are leads, not proof of virality.
- Check the original article and primary research before making factual claims.
- Use licensed or original images, footage and music.
- Avoid repetitive, mass-produced videos. Add original analysis and meaningful storytelling.
- Do not commit credentials, private analytics exports, or copyrighted media to this repository.

## Next development stages

1. Connect an approved AI provider for script drafting (optional; may require an API key and usage limits).
2. Add YouTube OAuth and Data API integration for authorized uploads.
3. Add YouTube Analytics reporting for your own channel.
4. Add compliant competitor/public-video research.
5. Add licensed asset sourcing, narration, subtitles and video rendering.
6. Add a review gate before publishing until quality and policy checks are reliable.

```python
"""
The Strategic Review
====================

Main orchestration script for the weekly intelligence briefing.

Pipeline:

1. Load configuration
2. Collect news
3. Score and filter articles
4. Summarise selected articles
5. Generate the main newsletter
6. Generate the Strategic Outlook
7. Decide whether charts are useful
8. Build the HTML email
9. Send via Gmail
10. Save the issue to memory

This file intentionally contains orchestration only.
Individual components live under src/.
"""

from __future__ import annotations

import logging
import sys
from datetime import datetime, timezone
from pathlib import Path

from src.collectors.rss_collector import collect_articles
from src.analysis.relevance_filter import filter_articles
from src.ai.summariser import summarise_articles
from src.ai.editor import create_newsletter
from src.ai.strategic import create_strategic_outlook
from src.charts.decision import decide_charts
from src.email.builder import build_email
from src.email.sender import send_email
from src.memory.tracker import add_issue


# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------

ROOT_DIR = Path(__file__).resolve().parent
CONFIG_FILE = ROOT_DIR / "config.json"


# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)

logger = logging.getLogger("strategic-review")


# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

def load_config() -> dict:
    """Load newsletter configuration from config.json."""

    if not CONFIG_FILE.exists():
        raise FileNotFoundError(
            f"Configuration file not found: {CONFIG_FILE}"
        )

    import json

    with CONFIG_FILE.open("r", encoding="utf-8") as file:
        return json.load(file)


# ---------------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------------

def validate_config(config: dict) -> None:
    """Validate the minimum configuration required to run."""

    required_sections = [
        "newsletter",
        "recipient",
        "regions",
        "topics",
        "sections",
        "models",
    ]

    missing = [
        section
        for section in required_sections
        if section not in config
    ]

    if missing:
        raise ValueError(
            f"Missing configuration sections: {', '.join(missing)}"
        )

    if not config["recipient"].get("email"):
        raise ValueError(
            "No recipient email is configured."
        )

    if not config["models"].get("triage"):
        raise ValueError(
            "No triage model is configured."
        )

    if not config["models"].get("editor"):
        raise ValueError(
            "No editor model is configured."
        )


# ---------------------------------------------------------------------------
# Pipeline stages
# ---------------------------------------------------------------------------

def collect_news() -> list[dict]:
    """Collect articles from configured news sources."""

    logger.info("Collecting news articles...")

    articles = collect_articles()

    if not articles:
        raise RuntimeError(
            "No articles were collected. "
            "Check the configured RSS feeds and internet connection."
        )

    logger.info(
        "Collected %d articles.",
        len(articles),
    )

    return articles


def select_important_news(
    articles: list[dict],
) -> list[dict]:
    """Score articles and retain the most strategically relevant stories."""

    logger.info(
        "Scoring articles for strategic relevance..."
    )

    selected = filter_articles(articles)

    if not selected:
        raise RuntimeError(
            "The relevance filter returned no articles."
        )

    logger.info(
        "Selected %d strategically relevant articles.",
        len(selected),
    )

    return selected


def generate_research(
    articles: list[dict],
) -> str:
    """Turn selected articles into structured research notes."""

    logger.info(
        "Generating research summaries..."
    )

    research = summarise_articles(articles)

    if not research or not research.strip():
        raise RuntimeError(
            "The research summariser returned empty output."
        )

    return research


def generate_newsletter(
    research: str,
) -> str:
    """Generate the main newsletter content."""

    logger.info(
        "Generating the main newsletter..."
    )

    newsletter = create_newsletter(research)

    if not newsletter or not newsletter.strip():
        raise RuntimeError(
            "The newsletter editor returned empty output."
        )

    return newsletter


def generate_outlook(
    research: str,
) -> str:
    """Generate the Strategic Outlook section."""

    logger.info(
        "Generating Strategic Outlook..."
    )

    outlook = create_strategic_outlook(research)

    if not outlook or not outlook.strip():
        logger.warning(
            "Strategic Outlook generation returned no content."
        )
        return ""

    return outlook


def generate_chart_plan(
    research: str,
) -> list[dict]:
    """
    Ask the chart decision engine whether useful charts should be included.

    Actual chart generation is handled separately by the chart subsystem.
    """

    logger.info(
        "Determining whether charts would improve this week's briefing..."
    )

    try:
        chart_plan = decide_charts(research)

    except Exception:
        logger.exception(
            "Chart decision stage failed. Continuing without charts."
        )
        return []

    if not isinstance(chart_plan, list):
        logger.warning(
            "Chart decision engine returned an unexpected format."
        )
        return []

    logger.info(
        "Chart suggestions: %d",
        len(chart_plan),
    )

    return chart_plan


def build_newsletter_email(
    newsletter: str,
    outlook: str,
    chart_plan: list[dict],
) -> str:
    """Build the final HTML email."""

    logger.info(
        "Building HTML email..."
    )

    combined_content = newsletter.strip()

    if outlook:
        combined_content += (
            "\n\n"
            "## Strategic Outlook\n\n"
            f"{outlook.strip()}"
        )

    html = build_email(
        combined_content,
        chart_plan=chart_plan,
    )

    if not html or not html.strip():
        raise RuntimeError(
            "The email builder returned empty HTML."
        )

    return html


def deliver_email(html: str) -> None:
    """Send the finished newsletter through Gmail."""

    logger.info(
        "Sending The Strategic Review..."
    )

    send_email(html)

    logger.info(
        "Newsletter sent successfully."
    )


def save_issue(
    newsletter: str,
    outlook: str,
) -> None:
    """Save the generated issue to the project's memory system."""

    logger.info(
        "Saving issue to newsletter history..."
    )

    combined_content = newsletter.strip()

    if outlook:
        combined_content += (
            "\n\n"
            "## Strategic Outlook\n\n"
            f"{outlook.strip()}"
        )

    add_issue(combined_content)


# ---------------------------------------------------------------------------
# Main entry point
# ---------------------------------------------------------------------------

def main() -> int:
    """
    Run the complete newsletter pipeline.

    Returns:
        0 on success.
        1 on failure.
    """

    started_at = datetime.now(timezone.utc)

    logger.info("=" * 70)
    logger.info("THE STRATEGIC REVIEW")
    logger.info("Weekly Intelligence Briefing")
    logger.info("=" * 70)

    try:
        # ---------------------------------------------------------------
        # 1. Configuration
        # ---------------------------------------------------------------

        config = load_config()
        validate_config(config)

        newsletter_name = config["newsletter"]["name"]

        logger.info(
            "Newsletter: %s",
            newsletter_name,
        )

        # ---------------------------------------------------------------
        # 2. News collection
        # ---------------------------------------------------------------

        articles = collect_news()

        # ---------------------------------------------------------------
        # 3. Relevance filtering
        # ---------------------------------------------------------------

        important_articles = select_important_news(
            articles
        )

        # ---------------------------------------------------------------
        # 4. Research generation
        # ---------------------------------------------------------------

        research = generate_research(
            important_articles
        )

        # ---------------------------------------------------------------
        # 5. Main newsletter
        # ---------------------------------------------------------------

        newsletter = generate_newsletter(
            research
        )

        # ---------------------------------------------------------------
        # 6. Strategic Outlook
        # ---------------------------------------------------------------

        outlook = generate_outlook(
            research
        )

        # ---------------------------------------------------------------
        # 7. Chart planning
        # ---------------------------------------------------------------

        chart_plan = generate_chart_plan(
            research
        )

        # ---------------------------------------------------------------
        # 8. HTML email
        # ---------------------------------------------------------------

        html = build_newsletter_email(
            newsletter=newsletter,
            outlook=outlook,
            chart_plan=chart_plan,
        )

        # ---------------------------------------------------------------
        # 9. Email delivery
        # ---------------------------------------------------------------

        deliver_email(html)

        # ---------------------------------------------------------------
        # 10. Save memory
        # ---------------------------------------------------------------

        save_issue(
            newsletter=newsletter,
            outlook=outlook,
        )

        # ---------------------------------------------------------------
        # Completion
        # ---------------------------------------------------------------

        elapsed = (
            datetime.now(timezone.utc)
            - started_at
        )

        logger.info("=" * 70)
        logger.info(
            "THE STRATEGIC REVIEW completed successfully."
        )
        logger.info(
            "Execution time: %s",
            elapsed,
        )
        logger.info("=" * 70)

        return 0

    except KeyboardInterrupt:
        logger.warning(
            "Newsletter generation interrupted by user."
        )
        return 1

    except Exception as exc:
        logger.exception(
            "Newsletter generation failed: %s",
            exc,
        )

        return 1


if __name__ == "__main__":
    sys.exit(main())
```

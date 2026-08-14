"""
Newsletter assembler for The Strategic Review.

This module combines the different editorial components into one
complete weekly issue.

It does not:
- collect news;
- perform research;
- generate charts;
- send emails.

Those responsibilities remain in their respective modules.

Its job is to assemble the finished components in the correct editorial
order.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Data model
# ---------------------------------------------------------------------------

@dataclass
class NewsletterIssue:
    """
    Represents one complete issue of The Strategic Review.
    """

    title: str = "The Strategic Review"

    issue_date: str = ""

    main_content: str = ""

    strategic_outlook: str = ""

    calendar: str = ""

    things_to_watch: str = ""

    charts: list[dict[str, Any]] = field(
        default_factory=list
    )

    sources: list[str] = field(
        default_factory=list
    )

    metadata: dict[str, Any] = field(
        default_factory=dict
    )


# ---------------------------------------------------------------------------
# Date helpers
# ---------------------------------------------------------------------------

def get_issue_date() -> str:
    """
    Return today's date in a human-readable format.
    """

    return datetime.now().strftime(
        "%d %B %Y"
    )


# ---------------------------------------------------------------------------
# Section cleaning
# ---------------------------------------------------------------------------

def clean_section(
    content: str | None,
) -> str:
    """
    Clean a generated section before insertion into the issue.
    """

    if not content:
        return ""

    return content.strip()


# ---------------------------------------------------------------------------
# Things to watch
# ---------------------------------------------------------------------------

def build_things_to_watch(
    calendar_events: list[dict[str, Any]],
) -> str:
    """
    Build the 'Things to Watch Next Week' section from upcoming events.

    This deliberately focuses on the highest-priority events rather than
    reproducing the entire calendar.
    """

    if not calendar_events:

        return (
            "## Things to Watch Next Week\n\n"
            "No single upcoming event currently stands out as a major "
            "strategic inflection point. This section will be updated "
            "when significant developments emerge."
        )

    # Sort by importance first, then date.
    events = sorted(
        calendar_events,
        key=lambda event: (
            -int(
                event.get(
                    "importance",
                    1,
                )
            ),
            event.get(
                "date",
                "",
            ),
        ),
    )

    # Keep this section short enough that it doesn't simply duplicate
    # the calendar.
    events = events[:5]

    lines = [
        "## Things to Watch Next Week",
        "",
    ]

    for event in events:

        name = event.get(
            "event",
            "Unnamed event",
        )

        date = event.get(
            "date",
            "",
        )

        importance = int(
            event.get(
                "importance",
                1,
            )
        )

        why = event.get(
            "why_it_matters",
            "",
        )

        lines.append(
            f"### {name}"
        )

        if date:

            lines.append(
                f"**Date:** {date}"
            )

        lines.append(
            f"**Strategic importance:** "
            f"{importance}/5"
        )

        if why:

            lines.append(
                f"\n{why}"
            )

        lines.append("")

    return "\n".join(
        lines
    ).strip()


# ---------------------------------------------------------------------------
# Source collection
# ---------------------------------------------------------------------------

def collect_sources(
    research: dict[str, Any] | None,
) -> list[str]:
    """
    Extract unique source names from research data.

    This is deliberately defensive because research formats can evolve.
    """

    if not research:
        return []

    sources: list[str] = []

    articles = research.get(
        "articles",
        [],
    )

    if not isinstance(
        articles,
        list,
    ):
        return []

    for article in articles:

        if not isinstance(
            article,
            dict,
        ):
            continue

        source = article.get(
            "source"
        )

        if not source:
            continue

        source = str(
            source
        ).strip()

        if (
            source
            and source not in sources
        ):
            sources.append(
                source
            )

    return sources


# ---------------------------------------------------------------------------
# Source section
# ---------------------------------------------------------------------------

def build_sources_section(
    sources: list[str],
) -> str:
    """
    Build a compact sources section.
    """

    if not sources:
        return ""

    lines = [
        "## Sources",
        "",
    ]

    for source in sources:

        lines.append(
            f"- {source}"
        )

    return "\n".join(
        lines
    )


# ---------------------------------------------------------------------------
# Main assembly
# ---------------------------------------------------------------------------

def assemble_issue(
    main_content: str,
    strategic_outlook: str = "",
    calendar_markdown: str = "",
    calendar_events: list[dict[str, Any]] | None = None,
    chart_plan: list[dict[str, Any]] | None = None,
    sources: list[str] | None = None,
    issue_date: str | None = None,
) -> NewsletterIssue:
    """
    Assemble all generated sections into one NewsletterIssue.

    The editorial order is:

    1. Main newsletter
    2. Strategic Outlook
    3. Things to Watch Next Week
    4. International Calendar
    5. Sources
    """

    if not main_content or not main_content.strip():

        raise ValueError(
            "Main newsletter content cannot be empty."
        )

    calendar_events = (
        calendar_events
        or []
    )

    chart_plan = (
        chart_plan
        or []
    )

    sources = (
        sources
        or []
    )

    if issue_date is None:

        issue_date = get_issue_date()

    things_to_watch = (
        build_things_to_watch(
            calendar_events
        )
    )

    issue = NewsletterIssue(
        title="The Strategic Review",
        issue_date=issue_date,
        main_content=clean_section(
            main_content
        ),
        strategic_outlook=clean_section(
            strategic_outlook
        ),
        calendar=clean_section(
            calendar_markdown
        ),
        things_to_watch=clean_section(
            things_to_watch
        ),
        charts=chart_plan,
        sources=sources,
    )

    logger.info(
        "Newsletter issue assembled for %s.",
        issue_date,
    )

    return issue


# ---------------------------------------------------------------------------
# Markdown export
# ---------------------------------------------------------------------------

def issue_to_markdown(
    issue: NewsletterIssue,
) -> str:
    """
    Convert a NewsletterIssue into the final Markdown document.

    This is what will eventually be passed into the HTML builder.
    """

    sections: list[str] = []

    # Main newsletter
    sections.append(
        issue.main_content
    )

    # Strategic Outlook
    if issue.strategic_outlook:

        sections.append(
            issue.strategic_outlook
        )

    # Things to Watch
    if issue.things_to_watch:

        sections.append(
            issue.things_to_watch
        )

    # Calendar
    if issue.calendar:

        sections.append(
            issue.calendar
        )

    # Sources
    sources_section = (
        build_sources_section(
            issue.sources
        )
    )

    if sources_section:

        sections.append(
            sources_section
        )

    return (
        "\n\n---\n\n".join(
            sections
        )
        .strip()
    )


# ---------------------------------------------------------------------------
# Issue validation
# ---------------------------------------------------------------------------

def validate_issue(
    issue: NewsletterIssue,
) -> tuple[bool, list[str]]:
    """
    Validate an issue before it is sent.

    Returns:

        (is_valid, errors)
    """

    errors: list[str] = []

    if not issue.title:

        errors.append(
            "Issue has no title."
        )

    if not issue.issue_date:

        errors.append(
            "Issue has no issue date."
        )

    if not issue.main_content:

        errors.append(
            "Issue has no main content."
        )

    # A newsletter can technically be sent without an outlook, calendar
    # or chart, so those are warnings rather than hard failures.

    if not issue.strategic_outlook:

        logger.warning(
            "Issue has no Strategic Outlook."
        )

    if not issue.calendar:

        logger.warning(
            "Issue has no International Calendar."
        )

    if not issue.things_to_watch:

        logger.warning(
            "Issue has no Things to Watch section."
        )

    return (
        len(errors) == 0,
        errors,
    )


# ---------------------------------------------------------------------------
# Convenience function
# ---------------------------------------------------------------------------

def prepare_final_markdown(
    main_content: str,
    strategic_outlook: str = "",
    calendar_markdown: str = "",
    calendar_events: list[dict[str, Any]] | None = None,
    chart_plan: list[dict[str, Any]] | None = None,
    sources: list[str] | None = None,
    issue_date: str | None = None,
) -> tuple[
    NewsletterIssue,
    str,
]:
    """
    Assemble and validate an issue, then return both the structured issue
    and its final Markdown representation.
    """

    issue = assemble_issue(
        main_content=main_content,
        strategic_outlook=strategic_outlook,
        calendar_markdown=calendar_markdown,
        calendar_events=calendar_events,
        chart_plan=chart_plan,
        sources=sources,
        issue_date=issue_date,
    )

    valid, errors = validate_issue(
        issue
    )

    if not valid:

        raise RuntimeError(
            "Newsletter validation failed: "
            + "; ".join(errors)
        )

    markdown = issue_to_markdown(
        issue
    )

    return (
        issue,
        markdown,
    )
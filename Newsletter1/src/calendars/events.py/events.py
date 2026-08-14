"""
International calendar system for The Strategic Review.

This module collects and organises upcoming events that may be relevant
to the newsletter's geopolitical, diplomatic, economic and security
coverage.

The calendar is intentionally kept separate from the news collector.

News tells us:
    "What happened?"

The calendar tells us:
    "What is about to happen?"
"""

from __future__ import annotations

import logging
import os
from datetime import date, datetime, timedelta
from typing import Any

from openai import OpenAI


logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

DEFAULT_MODEL = "gpt-5.5-mini"

DEFAULT_LOOKAHEAD_DAYS = 14

MAX_EVENTS = 15


# ---------------------------------------------------------------------------
# OpenAI client
# ---------------------------------------------------------------------------

def get_openai_client() -> OpenAI:
    """
    Create the OpenAI client from the environment.
    """

    api_key = os.getenv(
        "OPENAI_API_KEY"
    )

    if not api_key:
        raise RuntimeError(
            "OPENAI_API_KEY is not set."
        )

    return OpenAI(
        api_key=api_key
    )


# ---------------------------------------------------------------------------
# Date helpers
# ---------------------------------------------------------------------------

def get_current_date() -> date:
    """
    Return today's local date.

    GitHub Actions runs in UTC by default, which is close enough for the
    weekly calendar. The workflow can later explicitly set the timezone
    if desired.
    """

    return datetime.now().date()


def get_calendar_window(
    days: int = DEFAULT_LOOKAHEAD_DAYS,
) -> tuple[date, date]:
    """
    Return the start and end dates for the calendar search.
    """

    start = get_current_date()

    end = start + timedelta(
        days=days
    )

    return (
        start,
        end,
    )


# ---------------------------------------------------------------------------
# Calendar prompt
# ---------------------------------------------------------------------------

def build_calendar_prompt(
    start_date: date,
    end_date: date,
) -> str:
    """
    Build the calendar research prompt.
    """

    return f"""
You are the calendar researcher for
"The Strategic Review", a weekly geopolitical and economic briefing.

Identify important events taking place between:

START:
{start_date.isoformat()}

END:
{end_date.isoformat()}

The reader is particularly interested in:

- geopolitics;
- international diplomacy;
- economics;
- international security;
- Mexico;
- United States;
- Europe;
- Asia;
- major international institutions.

Look for events such as:

- elections;
- referendums;
- presidential or parliamentary votes;
- diplomatic summits;
- G7 meetings;
- G20 meetings;
- NATO meetings;
- EU meetings;
- BRICS meetings;
- UN meetings;
- major bilateral summits;
- peace negotiations;
- treaty deadlines;
- sanctions deadlines;
- central-bank interest-rate decisions;
- major inflation releases;
- major GDP releases;
- important trade announcements;
- parliamentary votes with international implications;
- major international conferences;
- significant military exercises;
- major diplomatic anniversaries;
- major international sporting events ONLY where they have meaningful
  geopolitical or diplomatic relevance.

Do not include ordinary local events merely because they happen nearby.

For Madrid/Spain specifically, include events only if they are:

- internationally significant;
- diplomatically significant;
- economically significant;
- historically significant;
- or otherwise genuinely interesting to a reader interested in
  international affairs.

SOURCE DISCIPLINE

Do not invent dates.

If the exact date is uncertain, do not include the event.

Do not invent conferences or meetings.

Use only events that can be reasonably established from reliable
information.

Return ONLY valid JSON.

Use this structure:

[
  {{
    "date": "YYYY-MM-DD",
    "event": "Name of event",
    "location": "City / country or online",
    "category": "election / diplomacy / economics / security / institution / other",
    "actors": [
      "Actor 1",
      "Actor 2"
    ],
    "why_it_matters": "Concise explanation.",
    "importance": 1,
    "source": "Source or publication"
  }}
]

IMPORTANCE

Use:

5 = extremely important internationally

4 = highly important

3 = useful for a geopolitics/economics reader

2 = interesting but limited significance

1 = minor

Return no more than {MAX_EVENTS} events.

Prefer quality over quantity.
"""


# ---------------------------------------------------------------------------
# Model call
# ---------------------------------------------------------------------------

def fetch_calendar_events(
    start_date: date | None = None,
    end_date: date | None = None,
) -> list[dict[str, Any]]:
    """
    Retrieve upcoming international events.

    If dates aren't provided, the default lookahead period is used.
    """

    if start_date is None or end_date is None:

        start_date, end_date = (
            get_calendar_window()
        )

    client = get_openai_client()

    model = os.getenv(
        "CALENDAR_MODEL",
        DEFAULT_MODEL,
    )

    prompt = build_calendar_prompt(
        start_date,
        end_date,
    )

    logger.info(
        "Researching international calendar events from %s to %s.",
        start_date,
        end_date,
    )

    try:

        response = client.responses.create(
            model=model,
            input=prompt,
        )

    except Exception:

        logger.exception(
            "Calendar research request failed."
        )

        return []

    raw_output = response.output_text.strip()

    if not raw_output:
        logger.warning(
            "Calendar model returned empty output."
        )

        return []

    import json

    try:

        events = json.loads(
            raw_output
        )

    except json.JSONDecodeError:

        logger.error(
            "Calendar model returned invalid JSON."
        )

        return []

    if not isinstance(
        events,
        list,
    ):
        logger.warning(
            "Calendar model returned an unexpected format."
        )

        return []

    return normalise_events(
        events
    )


# ---------------------------------------------------------------------------
# Event validation
# ---------------------------------------------------------------------------

VALID_CATEGORIES = {
    "election",
    "diplomacy",
    "economics",
    "security",
    "institution",
    "other",
}


def parse_event_date(
    value: Any,
) -> date | None:
    """
    Convert an ISO date string into a date object.
    """

    if isinstance(
        value,
        date,
    ):
        return value

    if not isinstance(
        value,
        str,
    ):
        return None

    try:

        return date.fromisoformat(
            value
        )

    except ValueError:

        return None


def normalise_event(
    event: dict[str, Any],
) -> dict[str, Any] | None:
    """
    Validate and normalise a single event.
    """

    if not isinstance(
        event,
        dict,
    ):
        return None

    event_date = parse_event_date(
        event.get(
            "date"
        )
    )

    if event_date is None:
        return None

    event_name = str(
        event.get(
            "event",
            "",
        )
    ).strip()

    if not event_name:
        return None

    location = str(
        event.get(
            "location",
            "",
        )
    ).strip()

    category = str(
        event.get(
            "category",
            "other",
        )
    ).strip().lower()

    if category not in VALID_CATEGORIES:
        category = "other"

    actors = event.get(
        "actors",
        [],
    )

    if not isinstance(
        actors,
        list,
    ):
        actors = []

    actors = [
        str(actor).strip()
        for actor in actors
        if str(actor).strip()
    ]

    why_it_matters = str(
        event.get(
            "why_it_matters",
            "",
        )
    ).strip()

    source = str(
        event.get(
            "source",
            "",
        )
    ).strip()

    try:

        importance = int(
            event.get(
                "importance",
                1,
            )
        )

    except (
        TypeError,
        ValueError,
    ):

        importance = 1

    importance = max(
        1,
        min(
            importance,
            5,
        ),
    )

    return {
        "date": event_date.isoformat(),
        "event": event_name,
        "location": location,
        "category": category,
        "actors": actors,
        "why_it_matters": why_it_matters,
        "importance": importance,
        "source": source,
    }


def normalise_events(
    events: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """
    Validate, deduplicate and sort events.
    """

    normalised = []

    seen = set()

    for event in events:

        clean_event = normalise_event(
            event
        )

        if clean_event is None:
            continue

        key = (
            clean_event["date"],
            clean_event["event"].lower(),
        )

        if key in seen:
            continue

        seen.add(key)

        normalised.append(
            clean_event
        )

    normalised.sort(
        key=lambda item: (
            item["date"],
            -item["importance"],
        )
    )

    return normalised[
        :MAX_EVENTS
    ]


# ---------------------------------------------------------------------------
# Markdown formatting
# ---------------------------------------------------------------------------

def format_calendar_markdown(
    events: list[dict[str, Any]],
) -> str:
    """
    Convert calendar events into Markdown suitable for the newsletter.
    """

    if not events:
        return (
            "## International Calendar\n\n"
            "No major upcoming events were identified for the period "
            "covered by this issue."
        )

    lines = [
        "## International Calendar",
        "",
        "The following events are worth keeping an eye on over the "
        "coming two weeks.",
        "",
    ]

    for event in events:

        event_date = event["date"]

        event_name = event["event"]

        location = event["location"]

        category = event["category"].title()

        why = event["why_it_matters"]

        source = event["source"]

        lines.append(
            f"### {event_date} — {event_name}"
        )

        if location:
            lines.append(
                f"**Location:** {location}"
            )

        lines.append(
            f"**Category:** {category}"
        )

        if event["actors"]:

            lines.append(
                "**Key actors:** "
                + ", ".join(
                    event["actors"]
                )
            )

        if why:

            lines.append(
                f"\n{why}"
            )

        if source:

            lines.append(
                f"\n*Source: {source}*"
            )

        lines.append("")

    return "\n".join(
        lines
    )


# ---------------------------------------------------------------------------
# Public convenience function
# ---------------------------------------------------------------------------

def get_upcoming_calendar(
    days: int = DEFAULT_LOOKAHEAD_DAYS,
) -> tuple[
    list[dict[str, Any]],
    str,
]:
    """
    Retrieve upcoming events and return both structured data and Markdown.
    """

    start_date, end_date = (
        get_calendar_window(
            days
        )
    )

    events = fetch_calendar_events(
        start_date=start_date,
        end_date=end_date,
    )

    markdown = format_calendar_markdown(
        events
    )

    return (
        events,
        markdown,
    )
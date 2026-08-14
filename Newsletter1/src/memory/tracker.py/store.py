"""
Persistent editorial memory for The Strategic Review.

This module stores structured information from previous newsletter issues
so that future editions can follow developments over time.

The memory system is intentionally lightweight and file-based. This keeps
the project simple enough to run entirely through GitHub Actions without
requiring a database.

Memory is used for:

- ongoing geopolitical stories;
- previous "Things to Watch" items;
- previous strategic assessments;
- important unresolved developments;
- follow-up tracking.

It is NOT intended to store arbitrary user information.
"""

from __future__ import annotations

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Any


logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------

ROOT_DIR = Path(__file__).resolve().parents[2]

MEMORY_DIRECTORY = (
    ROOT_DIR
    / "data"
    / "memory"
)

MEMORY_FILE = (
    MEMORY_DIRECTORY
    / "editorial_memory.json"
)


# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

MEMORY_VERSION = 1

MAX_ONGOING_STORIES = 50

MAX_WATCH_ITEMS = 50

MAX_PAST_ISSUES = 20


# ---------------------------------------------------------------------------
# Default memory
# ---------------------------------------------------------------------------

def create_empty_memory() -> dict[str, Any]:
    """
    Create a new empty memory structure.
    """

    return {
        "version": MEMORY_VERSION,

        "last_updated": None,

        "ongoing_stories": [],

        "watch_items": [],

        "strategic_assessments": [],

        "issues": [],
    }


# ---------------------------------------------------------------------------
# File handling
# ---------------------------------------------------------------------------

def ensure_memory_directory() -> None:
    """
    Ensure the persistent memory directory exists.
    """

    MEMORY_DIRECTORY.mkdir(
        parents=True,
        exist_ok=True,
    )


def load_memory() -> dict[str, Any]:
    """
    Load the persistent editorial memory.

    If no memory file exists, an empty memory structure is returned.
    """

    ensure_memory_directory()

    if not MEMORY_FILE.exists():

        logger.info(
            "No editorial memory found. Creating new memory."
        )

        return create_empty_memory()

    try:

        with MEMORY_FILE.open(
            "r",
            encoding="utf-8",
        ) as file:

            memory = json.load(
                file
            )

    except (
        OSError,
        json.JSONDecodeError,
    ):

        logger.exception(
            "Could not load editorial memory."
        )

        logger.warning(
            "Starting with empty editorial memory."
        )

        return create_empty_memory()

    if not isinstance(
        memory,
        dict,
    ):

        logger.warning(
            "Editorial memory has invalid structure."
        )

        return create_empty_memory()

    return normalise_memory(
        memory
    )


def save_memory(
    memory: dict[str, Any],
) -> None:
    """
    Persist editorial memory to disk.
    """

    ensure_memory_directory()

    memory = normalise_memory(
        memory
    )

    memory["last_updated"] = (
        datetime.utcnow().isoformat()
    )

    temporary_file = (
        MEMORY_FILE.with_suffix(
            ".tmp"
        )
    )

    try:

        with temporary_file.open(
            "w",
            encoding="utf-8",
        ) as file:

            json.dump(
                memory,
                file,
                indent=2,
                ensure_ascii=False,
            )

        temporary_file.replace(
            MEMORY_FILE
        )

    except OSError as exc:

        logger.exception(
            "Could not save editorial memory."
        )

        raise RuntimeError(
            "Failed to save editorial memory."
        ) from exc


# ---------------------------------------------------------------------------
# Normalisation
# ---------------------------------------------------------------------------

def normalise_memory(
    memory: dict[str, Any],
) -> dict[str, Any]:
    """
    Ensure the memory object has the expected fields.
    """

    default = create_empty_memory()

    for key, default_value in default.items():

        if key not in memory:

            memory[key] = default_value

    if not isinstance(
        memory["ongoing_stories"],
        list,
    ):
        memory["ongoing_stories"] = []

    if not isinstance(
        memory["watch_items"],
        list,
    ):
        memory["watch_items"] = []

    if not isinstance(
        memory["strategic_assessments"],
        list,
    ):
        memory["strategic_assessments"] = []

    if not isinstance(
        memory["issues"],
        list,
    ):
        memory["issues"] = []

    memory["ongoing_stories"] = (
        memory["ongoing_stories"]
        [-MAX_ONGOING_STORIES:]
    )

    memory["watch_items"] = (
        memory["watch_items"]
        [-MAX_WATCH_ITEMS:]
    )

    memory["strategic_assessments"] = (
        memory["strategic_assessments"]
        [-MAX_WATCH_ITEMS:]
    )

    memory["issues"] = (
        memory["issues"]
        [-MAX_PAST_ISSUES:]
    )

    return memory


# ---------------------------------------------------------------------------
# Ongoing stories
# ---------------------------------------------------------------------------

def add_ongoing_story(
    memory: dict[str, Any],
    story: dict[str, Any],
) -> None:
    """
    Add or update an ongoing story.
    """

    if not story:
        return

    story_id = str(
        story.get(
            "id",
            "",
        )
    ).strip()

    title = str(
        story.get(
            "title",
            "",
        )
    ).strip()

    if not story_id:

        story_id = create_story_id(
            title
        )

    if not title:

        return

    story = dict(
        story
    )

    story["id"] = story_id

    story["updated_at"] = (
        datetime.utcnow().isoformat()
    )

    existing_index = None

    for index, existing in enumerate(
        memory["ongoing_stories"]
    ):

        if (
            existing.get("id")
            == story_id
        ):

            existing_index = index
            break

    if existing_index is not None:

        memory[
            "ongoing_stories"
        ][existing_index] = story

    else:

        memory[
            "ongoing_stories"
        ].append(
            story
        )

    memory[
        "ongoing_stories"
    ] = memory[
        "ongoing_stories"
    ][-MAX_ONGOING_STORIES:]


def create_story_id(
    title: str,
) -> str:
    """
    Create a simple stable identifier from a story title.
    """

    import re

    value = title.lower()

    value = re.sub(
        r"[^a-z0-9]+",
        "-",
        value,
    )

    value = value.strip("-")

    return value[:100] or "unnamed-story"


def get_ongoing_stories(
    memory: dict[str, Any],
) -> list[dict[str, Any]]:
    """
    Return currently tracked ongoing stories.
    """

    return list(
        memory.get(
            "ongoing_stories",
            [],
        )
    )


# ---------------------------------------------------------------------------
# Watch items
# ---------------------------------------------------------------------------

def add_watch_item(
    memory: dict[str, Any],
    item: dict[str, Any],
) -> None:
    """
    Store an item that the newsletter previously identified as something
    worth watching.
    """

    if not item:
        return

    item = dict(
        item
    )

    item.setdefault(
        "created_at",
        datetime.utcnow().isoformat(),
    )

    item.setdefault(
        "status",
        "pending",
    )

    memory[
        "watch_items"
    ].append(
        item
    )

    memory[
        "watch_items"
    ] = memory[
        "watch_items"
    ][-MAX_WATCH_ITEMS:]


def get_pending_watch_items(
    memory: dict[str, Any],
) -> list[dict[str, Any]]:
    """
    Return watch items that have not yet been resolved.
    """

    return [
        item
        for item in memory.get(
            "watch_items",
            [],
        )
        if item.get(
            "status",
            "pending",
        )
        == "pending"
    ]


def resolve_watch_item(
    memory: dict[str, Any],
    identifier: str,
    outcome: str,
) -> bool:
    """
    Mark a watch item as resolved.

    Returns True if an item was found.
    """

    for item in memory.get(
        "watch_items",
        [],
    ):

        item_id = str(
            item.get(
                "id",
                "",
            )
        )

        title = str(
            item.get(
                "title",
                "",
            )
        )

        if (
            identifier == item_id
            or identifier.lower()
            == title.lower()
        ):

            item["status"] = (
                "resolved"
            )

            item["outcome"] = (
                outcome
            )

            item["resolved_at"] = (
                datetime.utcnow()
                .isoformat()
            )

            return True

    return False


# ---------------------------------------------------------------------------
# Strategic assessments
# ---------------------------------------------------------------------------

def add_strategic_assessment(
    memory: dict[str, Any],
    assessment: dict[str, Any],
) -> None:
    """
    Store a strategic assessment from the current issue.
    """

    if not assessment:
        return

    assessment = dict(
        assessment
    )

    assessment.setdefault(
        "created_at",
        datetime.utcnow().isoformat(),
    )

    memory[
        "strategic_assessments"
    ].append(
        assessment
    )

    memory[
        "strategic_assessments"
    ] = memory[
        "strategic_assessments"
    ][-MAX_WATCH_ITEMS:]


def get_recent_assessments(
    memory: dict[str, Any],
    limit: int = 5,
) -> list[dict[str, Any]]:
    """
    Return the most recent strategic assessments.
    """

    assessments = memory.get(
        "strategic_assessments",
        [],
    )

    return assessments[
        -limit:
    ]


# ---------------------------------------------------------------------------
# Issue history
# ---------------------------------------------------------------------------

def record_issue(
    memory: dict[str, Any],
    issue: dict[str, Any],
) -> None:
    """
    Record a compact summary of a completed newsletter issue.
    """

    if not issue:
        return

    issue = dict(
        issue
    )

    issue.setdefault(
        "recorded_at",
        datetime.utcnow().isoformat(),
    )

    memory[
        "issues"
    ].append(
        issue
    )

    memory[
        "issues"
    ] = memory[
        "issues"
    ][-MAX_PAST_ISSUES:]


def get_previous_issue(
    memory: dict[str, Any],
) -> dict[str, Any] | None:
    """
    Return the most recent issue record.
    """

    issues = memory.get(
        "issues",
        [],
    )

    if not issues:
        return None

    return issues[-1]


# ---------------------------------------------------------------------------
# Memory context
# ---------------------------------------------------------------------------

def build_memory_context(
    memory: dict[str, Any],
) -> str:
    """
    Build a compact Markdown representation of previous editorial memory.

    This can be passed into the AI research/editorial stages.
    """

    lines = [
        "# Previous Strategic Review Memory",
        "",
    ]

    ongoing = get_ongoing_stories(
        memory
    )

    if ongoing:

        lines.append(
            "## Ongoing Stories"
        )

        lines.append("")

        for story in ongoing:

            title = story.get(
                "title",
                "Unnamed story",
            )

            status = story.get(
                "status",
                "ongoing",
            )

            summary = story.get(
                "summary",
                "",
            )

            lines.append(
                f"- **{title}** "
                f"({status})"
            )

            if summary:

                lines.append(
                    f"  - {summary}"
                )

        lines.append("")

    pending = get_pending_watch_items(
        memory
    )

    if pending:

        lines.append(
            "## Previous Things to Watch"
        )

        lines.append("")

        for item in pending:

            title = item.get(
                "title",
                "Unnamed item",
            )

            lines.append(
                f"- {title}"
            )

            outcome = item.get(
                "outcome",
                "",
            )

            if outcome:

                lines.append(
                    f"  - Previous outcome: "
                    f"{outcome}"
                )

        lines.append("")

    assessments = get_recent_assessments(
        memory,
        limit=5,
    )

    if assessments:

        lines.append(
            "## Recent Strategic Assessments"
        )

        lines.append("")

        for assessment in assessments:

            summary = assessment.get(
                "summary",
                "",
            )

            if summary:

                lines.append(
                    f"- {summary}"
                )

        lines.append("")

    previous_issue = (
        get_previous_issue(
            memory
        )
    )

    if previous_issue:

        lines.append(
            "## Previous Issue"
        )

        lines.append("")

        headline = previous_issue.get(
            "deep_dive_headline",
            "",
        )

        if headline:

            lines.append(
                f"- Previous Deep Dive: "
                f"{headline}"
            )

        date = previous_issue.get(
            "issue_date",
            "",
        )

        if date:

            lines.append(
                f"- Issue date: {date}"
            )

    return "\n".join(
        lines
    ).strip()


# ---------------------------------------------------------------------------
# Memory update
# ---------------------------------------------------------------------------

def update_memory_from_issue(
    memory: dict[str, Any],
    issue_date: str,
    deep_dive_subject: dict[str, Any] | None = None,
    watch_items: list[dict[str, Any]] | None = None,
    ongoing_stories: list[dict[str, Any]] | None = None,
    strategic_assessment: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """
    Update memory after a newsletter has successfully been assembled.

    The returned memory is not automatically written to disk. Call
    save_memory() after this function.
    """

    if deep_dive_subject:

        memory.setdefault(
            "issues",
            [],
        )

        issue_record = {
            "issue_date": issue_date,
            "deep_dive_headline": (
                deep_dive_subject.get(
                    "headline",
                    "",
                )
            ),
            "deep_dive_subject": (
                deep_dive_subject.get(
                    "subject",
                    "",
                )
            ),
        }

        record_issue(
            memory,
            issue_record,
        )

    if watch_items:

        for item in watch_items:

            add_watch_item(
                memory,
                item,
            )

    if ongoing_stories:

        for story in ongoing_stories:

            add_ongoing_story(
                memory,
                story,
            )

    if strategic_assessment:

        add_strategic_assessment(
            memory,
            strategic_assessment,
        )

    memory[
        "last_updated"
    ] = datetime.utcnow().isoformat()

    return normalise_memory(
        memory
    )
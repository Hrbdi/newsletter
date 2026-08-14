"""
Featured Deep Dive generator for The Strategic Review.

The Deep Dive is the long-form analytical centrepiece of each weekly
issue.

It takes the most strategically significant story/development from the
week and examines:

- what happened;
- how we got here;
- who the relevant actors are;
- what each actor wants;
- why the development matters;
- wider geopolitical/economic consequences;
- possible future scenarios.

The module deliberately operates separately from the main editor so the
Deep Dive can be substantially longer and more analytical.
"""

from __future__ import annotations

import json
import logging
import os
from typing import Any

from openai import OpenAI

from src.ai.prompts import get_deep_dive_prompt


logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

DEFAULT_MODEL = "gpt-5.5"

MIN_DEEP_DIVE_WORDS = 1200

MAX_DEEP_DIVE_WORDS = 2500


# ---------------------------------------------------------------------------
# OpenAI client
# ---------------------------------------------------------------------------

def get_openai_client() -> OpenAI:
    """
    Create the OpenAI client using the environment API key.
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
# Story selection
# ---------------------------------------------------------------------------

def build_story_selection_prompt(
    research: str,
) -> str:
    """
    Construct the prompt used to identify the best Deep Dive subject.
    """

    return f"""
You are the senior editor of "The Strategic Review", a weekly briefing
on geopolitics, economics, diplomacy and international security.

From the research below, identify the SINGLE development that would make
the strongest Featured Deep Dive.

The ideal subject should have:

- major geopolitical significance;
- meaningful consequences beyond the current week;
- several relevant actors;
- competing interests or interpretations;
- enough evidence for serious analysis;
- implications for international relations, economics, diplomacy or
  security.

Do NOT simply choose the most dramatic story.

Prefer a story with strategic depth.

The subject can concern:

- Mexico;
- the United States;
- Europe;
- Asia;
- another strategically relevant country;
- the EU;
- NATO;
- BRICS;
- the UN;
- another major international institution.

Return ONLY valid JSON in this exact structure:

{{
    "headline": "Proposed Deep Dive headline",
    "subject": "Short description of the subject",
    "reason": "Why this is the strongest Deep Dive subject",
    "key_articles": [
        "Article title or identifier"
    ]
}}

RESEARCH

{research}
"""


def select_deep_dive_subject(
    research: str,
) -> dict[str, Any] | None:
    """
    Select the most suitable Deep Dive subject from the week's research.
    """

    if not research or not research.strip():
        return None

    client = get_openai_client()

    model = os.getenv(
        "DEEP_DIVE_SELECTION_MODEL",
        "gpt-5.5-mini",
    )

    prompt = build_story_selection_prompt(
        research
    )

    logger.info(
        "Selecting Featured Deep Dive subject..."
    )

    try:

        response = client.responses.create(
            model=model,
            input=prompt,
        )

    except Exception:

        logger.exception(
            "Deep Dive subject selection failed."
        )

        return None

    raw_output = response.output_text.strip()

    if not raw_output:
        return None

    try:

        selection = json.loads(
            raw_output
        )

    except json.JSONDecodeError:

        logger.error(
            "Deep Dive selection returned invalid JSON."
        )

        return None

    if not isinstance(
        selection,
        dict,
    ):
        return None

    headline = str(
        selection.get(
            "headline",
            "",
        )
    ).strip()

    subject = str(
        selection.get(
            "subject",
            "",
        )
    ).strip()

    reason = str(
        selection.get(
            "reason",
            "",
        )
    ).strip()

    if not headline or not subject:
        return None

    return {
        "headline": headline,
        "subject": subject,
        "reason": reason,
        "key_articles": selection.get(
            "key_articles",
            [],
        ),
    }


# ---------------------------------------------------------------------------
# Deep Dive prompt
# ---------------------------------------------------------------------------

def build_deep_dive_prompt(
    research: str,
    subject: dict[str, Any],
) -> str:
    """
    Construct the complete Deep Dive generation prompt.
    """

    instructions = get_deep_dive_prompt()

    headline = subject.get(
        "headline",
        "Featured Deep Dive",
    )

    description = subject.get(
        "subject",
        "",
    )

    reason = subject.get(
        "reason",
        "",
    )

    return f"""
{instructions}

FEATURED SUBJECT

Headline:
{headline}

Subject:
{description}

Editorial reason for selection:
{reason}

CURRENT WEEK'S RESEARCH

{research}

LENGTH

Write approximately 1,500-2,500 words.

Do not artificially inflate the article to reach the word count.

If the evidence does not support a particular conclusion, say so.

SOURCE DISCIPLINE

Use only information supported by the supplied research.

Do not invent:

- statistics;
- quotations;
- events;
- diplomatic positions;
- historical claims;
- dates;
- agreements;
- military capabilities.

When making an important factual claim, identify the relevant source
naturally in the prose.

At the end of the article, include a short:

**Sources**

section listing the key publications used.

ANALYTICAL DISCIPLINE

Clearly distinguish between:

1. established facts;
2. informed interpretation;
3. plausible scenarios;
4. speculation.

Do not present speculation as fact.

Do not assume that any actor is behaving irrationally merely because
their behaviour conflicts with another actor's interests.

Analyse the incentives of all major actors.

STYLE

Use polished British English.

The article should read like serious geopolitical analysis rather than a
generic AI essay.

Avoid:

- sensationalism;
- clickbait;
- excessive rhetorical questions;
- moralising;
- repetitive conclusions;
- unnecessary jargon.

Use Markdown headings.

Do not mention this prompt.

Do not mention that you are an AI.

Do not refer to the research dossier.

Do not use emojis.
"""


# ---------------------------------------------------------------------------
# Deep Dive generation
# ---------------------------------------------------------------------------

def generate_deep_dive(
    research: str,
    subject: dict[str, Any],
) -> str:
    """
    Generate the final Featured Deep Dive.
    """

    if not research or not research.strip():
        raise ValueError(
            "Cannot generate Deep Dive without research."
        )

    if not subject:
        raise ValueError(
            "Cannot generate Deep Dive without a subject."
        )

    client = get_openai_client()

    model = os.getenv(
        "DEEP_DIVE_MODEL",
        DEFAULT_MODEL,
    )

    prompt = build_deep_dive_prompt(
        research,
        subject,
    )

    logger.info(
        "Generating Featured Deep Dive: %s",
        subject.get(
            "headline",
            "Unknown",
        ),
    )

    try:

        response = client.responses.create(
            model=model,
            input=prompt,
        )

    except Exception as exc:

        logger.exception(
            "Deep Dive generation failed."
        )

        raise RuntimeError(
            "Deep Dive generation failed."
        ) from exc

    deep_dive = response.output_text.strip()

    if not deep_dive:
        raise RuntimeError(
            "Deep Dive model returned empty output."
        )

    return deep_dive


# ---------------------------------------------------------------------------
# Word-count validation
# ---------------------------------------------------------------------------

def count_words(
    text: str,
) -> int:
    """
    Return an approximate word count.
    """

    return len(
        text.split()
    )


def validate_deep_dive(
    content: str,
) -> tuple[bool, list[str]]:
    """
    Validate the generated Deep Dive.

    Returns:
        (valid, warnings)
    """

    warnings: list[str] = []

    if not content or not content.strip():

        return (
            False,
            [
                "Deep Dive is empty."
            ],
        )

    word_count = count_words(
        content
    )

    if word_count < MIN_DEEP_DIVE_WORDS:

        warnings.append(
            f"Deep Dive is relatively short "
            f"({word_count} words)."
        )

    if word_count > MAX_DEEP_DIVE_WORDS:

        warnings.append(
            f"Deep Dive is longer than the recommended maximum "
            f"({word_count} words)."
        )

    required_concepts = [
        "why",
        "implications",
    ]

    lowered = content.lower()

    missing = [
        concept
        for concept in required_concepts
        if concept not in lowered
    ]

    if missing:

        warnings.append(
            "Deep Dive may lack explicit analytical sections for: "
            + ", ".join(
                missing
            )
        )

    # Warnings do not invalidate the article. The quality-control stage
    # can decide whether regeneration is necessary.
    return (
        True,
        warnings,
    )


# ---------------------------------------------------------------------------
# Public convenience function
# ---------------------------------------------------------------------------

def create_featured_deep_dive(
    research: str,
) -> tuple[
    dict[str, Any],
    str,
]:
    """
    Select the week's strongest Deep Dive subject and generate the
    corresponding article.

    Returns:

        (
            subject_metadata,
            deep_dive_markdown,
        )
    """

    subject = select_deep_dive_subject(
        research
    )

    if not subject:

        raise RuntimeError(
            "Could not identify a suitable Deep Dive subject."
        )

    deep_dive = generate_deep_dive(
        research=research,
        subject=subject,
    )

    valid, warnings = (
        validate_deep_dive(
            deep_dive
        )
    )

    if not valid:

        raise RuntimeError(
            "Generated Deep Dive failed validation."
        )

    for warning in warnings:

        logger.warning(
            "Deep Dive: %s",
            warning,
        )

    logger.info(
        "Featured Deep Dive generated successfully."
    )

    return (
        subject,
        deep_dive,
    )
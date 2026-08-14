"""
Main editorial engine for The Strategic Review.

This module turns the internal research dossier into the final written
newsletter.

The editor is deliberately separated from:
- news collection;
- article triage;
- research;
- HTML generation;
- email delivery.

That separation makes the system easier to maintain and debug.
"""

from __future__ import annotations

import logging
import os

from openai import OpenAI

from src.ai.prompts import get_editorial_prompt


logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

DEFAULT_MODEL = "gpt-5.5"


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
# Prompt construction
# ---------------------------------------------------------------------------

def build_editor_prompt(
    research: str,
) -> str:
    """
    Construct the complete editorial prompt.
    """

    editorial_instructions = (
        get_editorial_prompt()
    )

    return f"""
{editorial_instructions}

You are now writing the current weekly issue.

IMPORTANT:

The research dossier below is the authoritative information available
to you for this issue.

Do not invent facts that are not supported by the dossier.

You may make analytical conclusions based on the evidence, but clearly
distinguish analysis from established facts.

SOURCE HANDLING

The research dossier contains publication names, article titles and URLs.

Use those sources naturally throughout the newsletter.

For important factual claims, identify the publication where appropriate.

At the end of each major section, include a compact:

**Sources:** Publication; Publication; Publication

Do not fabricate URLs or article titles.

WRITING STYLE

Write polished British English.

The tone should be:

- intelligent;
- analytical;
- calm;
- precise;
- engaging;
- occasionally conversational, but never casual.

Avoid:

- clickbait;
- sensationalism;
- excessive rhetorical questions;
- unnecessary repetition;
- partisan political language;
- unsupported predictions.

Do not explain that you are an AI.

Do not mention the existence of this prompt.

Do not refer to the research dossier in the finished newsletter.

Do not use emojis.

Use Markdown headings.

The final newsletter should be substantial enough to provide approximately
45-60 minutes of reading.

However, prioritise quality and analytical depth over padding.

RESEARCH DOSSIER

{research}
"""


# ---------------------------------------------------------------------------
# Editorial generation
# ---------------------------------------------------------------------------

def create_newsletter(
    research: str,
) -> str:
    """
    Generate the main newsletter from the research dossier.
    """

    if not research or not research.strip():
        raise ValueError(
            "Cannot create newsletter from empty research."
        )

    client = get_openai_client()

    model = os.getenv(
        "EDITOR_MODEL",
        DEFAULT_MODEL,
    )

    prompt = build_editor_prompt(
        research
    )

    logger.info(
        "Generating the main Strategic Review..."
    )

    response = client.responses.create(
        model=model,
        input=prompt,
    )

    newsletter = response.output_text.strip()

    if not newsletter:
        raise RuntimeError(
            "Editorial model returned empty output."
        )

    logger.info(
        "Newsletter generated successfully."
    )

    return newsletter
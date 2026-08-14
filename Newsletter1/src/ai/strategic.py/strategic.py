"""
Strategic Outlook generator for The Strategic Review.

This module produces the forward-looking analytical component of the
newsletter.

It deliberately operates separately from the main editor so that the
newsletter can distinguish between:

- reporting what happened;
- analysing why it happened;
- assessing what may happen next.
"""

from __future__ import annotations

import logging
import os

from openai import OpenAI

from src.ai.prompts import get_outlook_prompt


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
    Create an OpenAI client using the environment API key.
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

def build_outlook_prompt(
    research: str,
) -> str:
    """
    Construct the Strategic Outlook prompt.
    """

    instructions = get_outlook_prompt()

    return f"""
{instructions}

CURRENT WEEK'S RESEARCH

{research}

IMPORTANT RULES

Base the assessment on the supplied research.

Do not invent events, statistics, quotations or future dates.

Separate:

- established facts;
- strong inferences;
- plausible scenarios;
- low-confidence possibilities.

Do not make predictions simply for the sake of making predictions.

The purpose of this section is to identify strategic trends that a reader
should continue monitoring after this week's headlines disappear.

Write approximately 1,000-1,500 words.

Use clear Markdown headings.

Suggested structure:

# Strategic Outlook

## The Big Picture

A concise assessment of the week's overall strategic direction.

## Shifting Relationships

Discuss important changes in relationships between countries,
organisations or geopolitical blocs.

## Economic Implications

Explain important economic consequences where relevant.

## Security Implications

Discuss military, alliance and broader security consequences.

## What Could Happen Next

Identify approximately 3-5 plausible developments.

For each:

- explain why it is plausible;
- identify the relevant actors;
- identify what evidence would confirm or undermine the scenario.

## Strategic Assessment

End with a concise assessment of the most important trend to monitor.
"""


# ---------------------------------------------------------------------------
# Public function
# ---------------------------------------------------------------------------

def create_strategic_outlook(
    research: str,
) -> str:
    """
    Generate the Strategic Outlook section.
    """

    if not research or not research.strip():
        raise ValueError(
            "Cannot create Strategic Outlook from empty research."
        )

    client = get_openai_client()

    model = os.getenv(
        "STRATEGIC_MODEL",
        DEFAULT_MODEL,
    )

    prompt = build_outlook_prompt(
        research
    )

    logger.info(
        "Generating Strategic Outlook..."
    )

    response = client.responses.create(
        model=model,
        input=prompt,
    )

    outlook = response.output_text.strip()

    if not outlook:
        raise RuntimeError(
            "Strategic Outlook model returned empty output."
        )

    logger.info(
        "Strategic Outlook generated successfully."
    )

    return outlook
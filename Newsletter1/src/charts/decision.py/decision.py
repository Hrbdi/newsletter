"""
Chart decision engine for The Strategic Review.

This module decides whether quantitative visualisations would materially
improve the weekly newsletter.

It does NOT generate charts.

The process is intentionally split into two stages:

1. Decide whether a chart is useful.
2. Retrieve the relevant data and generate the chart.

This prevents the newsletter from being filled with decorative or
irrelevant graphs.
"""

from __future__ import annotations

import json
import logging
import os
from typing import Any

from openai import OpenAI

from src.ai.prompts import get_chart_prompt


logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

DEFAULT_MODEL = "gpt-5.5-mini"

MAX_CHARTS = 3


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
# Prompt construction
# ---------------------------------------------------------------------------

def build_chart_prompt(
    research: str,
) -> str:
    """
    Construct the chart-decision prompt.
    """

    instructions = get_chart_prompt()

    return f"""
{instructions}

You are reviewing the following research for the current issue of
The Strategic Review.

RESEARCH

{research}

ADDITIONAL RULES

Only recommend a chart when it adds meaningful analytical value.

Prefer charts that show:

- changes over time;
- comparisons between countries;
- changes in trade or economic relationships;
- defence spending;
- energy trends;
- inflation;
- interest rates;
- migration;
- commodity prices;
- major geopolitical or economic indicators.

Do not recommend a chart simply because a number appears in the research.

Do not recommend more than {MAX_CHARTS} charts.

If the research contains insufficient quantitative information for a
useful chart, return an empty JSON list.

Return ONLY valid JSON.
"""


# ---------------------------------------------------------------------------
# Response parsing
# ---------------------------------------------------------------------------

def parse_chart_response(
    raw_output: str,
) -> list[dict[str, Any]]:
    """
    Parse and validate the model's JSON response.
    """

    try:
        result = json.loads(
            raw_output
        )

    except json.JSONDecodeError as exc:

        logger.error(
            "Chart decision model returned invalid JSON."
        )

        logger.debug(
            "Raw chart response: %s",
            raw_output,
        )

        raise RuntimeError(
            "Chart decision model returned invalid JSON."
        ) from exc

    if not isinstance(
        result,
        list,
    ):
        raise RuntimeError(
            "Chart decision model did not return a list."
        )

    return result


# ---------------------------------------------------------------------------
# Chart validation
# ---------------------------------------------------------------------------

VALID_CHART_TYPES = {
    "line",
    "bar",
    "grouped_bar",
    "area",
    "scatter",
}


def validate_chart_plan(
    chart_plan: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """
    Validate and normalise chart recommendations.

    Invalid recommendations are discarded rather than breaking the
    newsletter pipeline.
    """

    validated = []

    for chart in chart_plan:

        if not isinstance(
            chart,
            dict,
        ):
            continue

        title = str(
            chart.get(
                "title",
                "",
            )
        ).strip()

        chart_type = str(
            chart.get(
                "type",
                "",
            )
        ).strip().lower()

        reason = str(
            chart.get(
                "reason",
                "",
            )
        ).strip()

        data_needed = str(
            chart.get(
                "data_needed",
                "",
            )
        ).strip()

        preferred_source = str(
            chart.get(
                "preferred_source",
                "",
            )
        ).strip()

        if not title:
            continue

        if chart_type not in VALID_CHART_TYPES:
            logger.warning(
                "Ignoring unsupported chart type: %s",
                chart_type,
            )
            continue

        if not data_needed:
            continue

        validated.append(
            {
                "title": title,
                "type": chart_type,
                "reason": reason,
                "data_needed": data_needed,
                "preferred_source": preferred_source,
            }
        )

        if len(validated) >= MAX_CHARTS:
            break

    return validated


# ---------------------------------------------------------------------------
# Public function
# ---------------------------------------------------------------------------

def decide_charts(
    research: str,
) -> list[dict[str, Any]]:
    """
    Decide which charts, if any, should be considered for the newsletter.

    Returns a list of validated chart specifications.
    """

    if not research or not research.strip():
        logger.info(
            "No research supplied; skipping charts."
        )
        return []

    client = get_openai_client()

    model = os.getenv(
        "TRIAGE_MODEL",
        DEFAULT_MODEL,
    )

    prompt = build_chart_prompt(
        research
    )

    logger.info(
        "Evaluating whether charts would improve this week's issue..."
    )

    try:

        response = client.responses.create(
            model=model,
            input=prompt,
        )

    except Exception:

        logger.exception(
            "Chart decision request failed."
        )

        # Charts are optional. A chart failure should never prevent the
        # newsletter itself from being delivered.
        return []

    raw_output = response.output_text.strip()

    if not raw_output:

        logger.warning(
            "Chart decision model returned no output."
        )

        return []

    try:

        chart_plan = parse_chart_response(
            raw_output
        )

    except RuntimeError:

        # Again, charts are optional, so fail safely.
        return []

    validated = validate_chart_plan(
        chart_plan
    )

    logger.info(
        "Chart decision complete: %d chart(s) recommended.",
        len(validated),
    )

    return validated
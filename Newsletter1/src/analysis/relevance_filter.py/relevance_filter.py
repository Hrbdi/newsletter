"""
Strategic relevance filter for The Strategic Review.

This is the first AI triage stage.

The collector may return a large number of articles. We do not want
every article sent to the editorial model, both because that would be
expensive and because it would produce a bloated, repetitive briefing.

The filter therefore:

1. Removes obviously unusable articles.
2. Scores articles using the triage model.
3. Applies editorial rules.
4. Limits the final number of stories.
5. Returns structured article metadata for the research stage.
"""

from __future__ import annotations

import json
import logging
import os
from typing import Any

from openai import OpenAI

from src.collectors.rss_collector import article_fingerprint


logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

DEFAULT_MODEL = "gpt-5.5-mini"

DEFAULT_MAX_ARTICLES = 40

DEFAULT_MIN_SCORE = 12


# ---------------------------------------------------------------------------
# OpenAI client
# ---------------------------------------------------------------------------

def get_openai_client() -> OpenAI:
    """
    Create the OpenAI client.

    The API key is read from the environment rather than being stored
    in the repository.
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
# Article preparation
# ---------------------------------------------------------------------------

def prepare_article_for_triage(
    article: dict[str, Any],
) -> dict[str, Any]:
    """
    Reduce an article to the information needed by the triage model.
    """

    return {
        "id": article_fingerprint(article),
        "title": article.get(
            "title",
            "",
        ),
        "summary": article.get(
            "summary",
            "",
        ),
        "source": article.get(
            "source",
            "",
        ),
        "region": article.get(
            "region",
            "global",
        ),
        "category": article.get(
            "category",
            "global",
        ),
        "published": article.get(
            "published"
        ),
    }


# ---------------------------------------------------------------------------
# Prompt
# ---------------------------------------------------------------------------

def build_triage_prompt(
    articles: list[dict[str, Any]],
) -> str:
    """
    Build the structured triage prompt.
    """

    article_data = [
        prepare_article_for_triage(article)
        for article in articles
    ]

    return f"""
You are the senior news-triage analyst for
"The Strategic Review", a weekly geopolitical
intelligence briefing.

The newsletter focuses on:

- Geopolitics
- International diplomacy
- Economics
- International security
- Strategic competition
- Major political developments with international consequences

Primary geographical priorities:

1. Mexico
2. United States
3. Europe
4. Asia
5. Other countries with major strategic relevance

Your task is to evaluate the supplied news articles.

Do NOT simply select the most dramatic stories.

Prioritise developments that:

- materially change international relations;
- affect major powers or international institutions;
- alter diplomatic relationships;
- have significant economic consequences;
- affect trade, energy or strategic supply chains;
- concern NATO, EU, BRICS, G7, G20 or similar organisations;
- affect Mexico-US relations;
- affect US-China relations;
- concern Russia, Ukraine or European security;
- concern Taiwan or Indo-Pacific security;
- involve major elections with international consequences;
- indicate a meaningful change in government policy;
- represent a significant economic or monetary development.

Give lower scores to:

- celebrity news;
- entertainment;
- minor domestic political disputes;
- isolated crimes;
- routine political statements;
- opinion pieces with no significant new information;
- duplicate coverage of the same event;
- stories with little international significance.

SCORING

Score each article from 0 to 20.

0-5:
Very low strategic importance.

6-10:
Interesting but probably not worth inclusion.

11-14:
Potentially useful.

15-17:
Important story.

18-20:
Major strategic development.

Also assign:

- strategic_importance: 0-20
- confidence: 0-100
- region
- topic
- reason

TOPIC must be one of:

- geopolitics
- diplomacy
- economics
- security
- domestic-politics
- other

REGION should reflect the primary geographic focus.

Return ONLY valid JSON.

Format:

[
  {{
    "id": "...",
    "strategic_importance": 17,
    "confidence": 92,
    "region": "Europe",
    "topic": "security",
    "reason": "Short explanation."
  }}
]

Articles:

{json.dumps(article_data, ensure_ascii=False, indent=2)}
"""


# ---------------------------------------------------------------------------
# Model call
# ---------------------------------------------------------------------------

def score_articles(
    articles: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """
    Send articles to the triage model and return scores.
    """

    if not articles:
        return []

    client = get_openai_client()

    model = os.getenv(
        "TRIAGE_MODEL",
        DEFAULT_MODEL,
    )

    prompt = build_triage_prompt(
        articles
    )

    logger.info(
        "Sending %d articles to triage model.",
        len(articles),
    )

    response = client.responses.create(
        model=model,
        input=prompt,
    )

    raw_output = response.output_text.strip()

    if not raw_output:
        raise RuntimeError(
            "Triage model returned empty output."
        )

    try:
        result = json.loads(
            raw_output
        )

    except json.JSONDecodeError as exc:

        logger.error(
            "Invalid JSON returned by triage model."
        )

        logger.debug(
            "Raw triage output: %s",
            raw_output,
        )

        raise RuntimeError(
            "Triage model returned invalid JSON."
        ) from exc

    if not isinstance(result, list):
        raise RuntimeError(
            "Triage model did not return a JSON list."
        )

    return result


# ---------------------------------------------------------------------------
# Score validation
# ---------------------------------------------------------------------------

def normalise_score(
    value: Any,
) -> int:
    """
    Safely convert an AI-generated score to an integer from 0-20.
    """

    try:
        score = int(value)
    except (
        TypeError,
        ValueError,
    ):
        return 0

    return max(
        0,
        min(
            20,
            score,
        ),
    )


def normalise_confidence(
    value: Any,
) -> int:
    """
    Safely convert confidence to 0-100.
    """

    try:
        confidence = int(value)
    except (
        TypeError,
        ValueError,
    ):
        return 0

    return max(
        0,
        min(
            100,
            confidence,
        ),
    )


# ---------------------------------------------------------------------------
# Merge scores with article data
# ---------------------------------------------------------------------------

def merge_scores(
    articles: list[dict[str, Any]],
    scores: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """
    Merge AI scores back into the original article records.
    """

    score_lookup = {}

    for score in scores:

        article_id = score.get(
            "id"
        )

        if article_id:
            score_lookup[
                article_id
            ] = score

    enriched = []

    for article in articles:

        article_id = article_fingerprint(
            article
        )

        score = score_lookup.get(
            article_id
        )

        if not score:
            continue

        enriched_article = dict(
            article
        )

        enriched_article[
            "strategic_importance"
        ] = normalise_score(
            score.get(
                "strategic_importance"
            )
        )

        enriched_article[
            "triage_confidence"
        ] = normalise_confidence(
            score.get(
                "confidence"
            )
        )

        enriched_article[
            "triage_region"
        ] = score.get(
            "region",
            article.get(
                "region",
                "global",
            ),
        )

        enriched_article[
            "topic"
        ] = score.get(
            "topic",
            article.get(
                "category",
                "other",
            ),
        )

        enriched_article[
            "triage_reason"
        ] = score.get(
            "reason",
            "",
        )

        enriched.append(
            enriched_article
        )

    return enriched


# ---------------------------------------------------------------------------
# Editorial balancing
# ---------------------------------------------------------------------------

def calculate_adjusted_score(
    article: dict[str, Any],
) -> float:
    """
    Calculate the final ranking score.

    AI strategic importance is the main factor.

    Source priority provides a small bonus, but never overwhelms
    the AI assessment.

    Confidence slightly affects the final score.
    """

    importance = float(
        article.get(
            "strategic_importance",
            0,
        )
    )

    source_priority = float(
        article.get(
            "source_priority",
            3,
        )
    )

    confidence = float(
        article.get(
            "triage_confidence",
            0,
        )
    )

    source_bonus = (
        max(
            0,
            min(
                5,
                source_priority,
            ),
        )
        * 0.4
    )

    confidence_factor = (
        confidence / 100
    )

    return (
        importance
        + source_bonus
        + confidence_factor
    )


def apply_editorial_balance(
    articles: list[dict[str, Any]],
    maximum_articles: int,
) -> list[dict[str, Any]]:
    """
    Select articles while avoiding excessive concentration on one
    region or topic.

    This prevents a week dominated by, for example, US-China stories
    from completely eliminating Mexico, Europe or other important
    developments.
    """

    sorted_articles = sorted(
        articles,
        key=calculate_adjusted_score,
        reverse=True,
    )

    selected = []

    region_counts: dict[str, int] = {}
    topic_counts: dict[str, int] = {}

    # Maximum number of stories from one region/topic before we begin
    # preferring diversity.
    soft_region_limit = max(
        6,
        maximum_articles // 4,
    )

    soft_topic_limit = max(
        8,
        maximum_articles // 3,
    )

    # First pass: favour diversity.
    for article in sorted_articles:

        region = article.get(
            "triage_region",
            article.get(
                "region",
                "global",
            ),
        )

        topic = article.get(
            "topic",
            "other",
        )

        region_count = region_counts.get(
            region,
            0,
        )

        topic_count = topic_counts.get(
            topic,
            0,
        )

        if (
            region_count >= soft_region_limit
            or topic_count >= soft_topic_limit
        ):
            continue

        selected.append(
            article
        )

        region_counts[region] = (
            region_count + 1
        )

        topic_counts[topic] = (
            topic_count + 1
        )

        if len(selected) >= maximum_articles:
            break

    # Second pass: fill remaining slots with the highest-scoring stories.
    if len(selected) < maximum_articles:

        selected_ids = {
            article_fingerprint(article)
            for article in selected
        }

        for article in sorted_articles:

            if article_fingerprint(
                article
            ) in selected_ids:
                continue

            selected.append(
                article
            )

            if len(selected) >= maximum_articles:
                break

    return selected


# ---------------------------------------------------------------------------
# Public function
# ---------------------------------------------------------------------------

def filter_articles(
    articles: list[dict[str, Any]],
    maximum_articles: int = 40,
    minimum_score: int = 12,
) -> list[dict[str, Any]]:
    """
    Main public entry point.

    Args:
        articles:
            Raw articles from the RSS collector.

        maximum_articles:
            Maximum number of stories passed to the research stage.

        minimum_score:
            Minimum strategic importance required.

    Returns:
        Strategically relevant articles.
    """

    if not articles:
        return []

    # Remove exact duplicates before spending AI tokens on them.
    unique_articles = []

    seen = set()

    for article in articles:

        fingerprint = article_fingerprint(
            article
        )

        if fingerprint in seen:
            continue

        seen.add(
            fingerprint
        )

        unique_articles.append(
            article
        )

    logger.info(
        "Triage input: %d unique articles.",
        len(unique_articles),
    )

    # The model can process the complete collection, but if the source
    # count grows significantly we will batch this in a later optimisation.
    scores = score_articles(
        unique_articles
    )

    enriched = merge_scores(
        unique_articles,
        scores,
    )

    # Apply minimum relevance threshold.
    relevant = [
        article
        for article in enriched
        if article.get(
            "strategic_importance",
            0,
        ) >= minimum_score
    ]

    logger.info(
        "%d articles passed the minimum relevance score of %d.",
        len(relevant),
        minimum_score,
    )

    if not relevant:
        logger.warning(
            "No articles passed the relevance threshold."
        )
        return []

    selected = apply_editorial_balance(
        relevant,
        maximum_articles=maximum_articles,
    )

    logger.info(
        "Final triage selection: %d articles.",
        len(selected),
    )

    return selected
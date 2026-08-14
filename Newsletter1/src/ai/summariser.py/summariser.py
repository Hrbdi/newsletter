"""
Research summarisation layer for The Strategic Review.

This module takes strategically relevant news articles and converts them
into a structured research dossier.

The purpose is NOT to write the newsletter yet.

Instead, this stage should establish:

- what happened;
- where it happened;
- who was involved;
- what the sources say;
- why it matters;
- areas of agreement/disagreement;
- useful quantitative information;
- source attribution.

The editorial model later uses this dossier to write the newsletter.
"""

from __future__ import annotations

import json
import logging
import os
from collections import defaultdict
from typing import Any

from openai import OpenAI

from src.collectors.rss_collector import article_fingerprint


logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

DEFAULT_MODEL = "gpt-5.5-mini"

MAX_ARTICLES_PER_BATCH = 20


# ---------------------------------------------------------------------------
# OpenAI client
# ---------------------------------------------------------------------------

def get_openai_client() -> OpenAI:
    """
    Create the OpenAI client using the environment variable.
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
# Article formatting
# ---------------------------------------------------------------------------

def prepare_article(
    article: dict[str, Any],
) -> dict[str, Any]:
    """
    Prepare an article for the research model.

    Only information relevant to research is passed forward.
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
        "url": article.get(
            "url",
            "",
        ),
        "region": article.get(
            "triage_region",
            article.get(
                "region",
                "global",
            ),
        ),
        "topic": article.get(
            "topic",
            article.get(
                "category",
                "other",
            ),
        ),
        "published": article.get(
            "published"
        ),
        "strategic_importance": article.get(
            "strategic_importance",
            0,
        ),
        "triage_reason": article.get(
            "triage_reason",
            "",
        ),
    }


def build_article_batches(
    articles: list[dict[str, Any]],
) -> list[list[dict[str, Any]]]:
    """
    Split articles into manageable batches.

    Keeping batches reasonably small prevents one unusually large week's
    news cycle from producing an excessively large model request.
    """

    batches = []

    for index in range(
        0,
        len(articles),
        MAX_ARTICLES_PER_BATCH,
    ):
        batches.append(
            articles[
                index:index + MAX_ARTICLES_PER_BATCH
            ]
        )

    return batches


# ---------------------------------------------------------------------------
# Research prompt
# ---------------------------------------------------------------------------

def build_research_prompt(
    articles: list[dict[str, Any]],
) -> str:
    """
    Build the research prompt for a batch of articles.
    """

    prepared = [
        prepare_article(article)
        for article in articles
    ]

    return f"""
You are the research analyst for
"The Strategic Review", a weekly geopolitical and economic briefing.

You are NOT writing the newsletter.

Your job is to transform the supplied news articles into a rigorous
research dossier that another editor will later use.

The newsletter focuses on:

- geopolitics;
- diplomacy;
- economics;
- international security;
- strategic competition.

Priority regions:

- Mexico;
- United States;
- Europe;
- Asia;
- other strategically important regions.

For every significant development:

1. Identify WHAT happened.

2. Identify WHO the major actors are.

3. Identify WHERE it happened.

4. Identify WHEN it happened.

5. Explain WHY it matters.

6. Explain the likely immediate implications.

7. Identify possible longer-term implications when supported by the
   evidence.

8. Record relevant quantitative information.

9. Identify the source or sources supporting the information.

10. Distinguish reporting from interpretation.

SOURCE DISCIPLINE

You must use ONLY the information supplied in the articles.

Do not invent:

- facts;
- statistics;
- quotations;
- dates;
- government positions;
- diplomatic agreements;
- economic figures;
- military figures.

If an article makes an unsupported claim, do not automatically treat it
as established fact.

If multiple articles cover the same event:

- combine them;
- identify where they agree;
- identify meaningful disagreements;
- avoid repeating identical information.

Return ONLY valid JSON.

Use this structure:

{{
  "developments": [
    {{
      "headline": "Short descriptive title",
      "region": "Mexico / United States / Europe / Asia / Other",
      "topic": "geopolitics / diplomacy / economics / security / domestic-politics",
      "what_happened": "Factual summary.",
      "key_actors": [
        "Actor 1",
        "Actor 2"
      ],
      "why_it_matters": "Strategic significance.",
      "immediate_implications": [
        "Implication 1",
        "Implication 2"
      ],
      "long_term_implications": [
        "Potential implication 1"
      ],
      "quantitative_data": [
        {{
          "metric": "Name of metric",
          "value": "Value",
          "unit": "Unit",
          "date": "Date",
          "source": "Source"
        }}
      ],
      "source_assessment": "Brief assessment of source coverage.",
      "sources": [
        {{
          "publication": "Publication",
          "title": "Article title",
          "url": "Article URL"
        }}
      ],
      "confidence": 0
    }}
  ]
}}

CONFIDENCE

Give each development a confidence score from 0 to 100.

Use:

90-100:
Strongly established by reliable reporting.

75-89:
Well supported but with some uncertainty.

50-74:
Some credible evidence but meaningful uncertainty.

Below 50:
Weakly supported or substantially uncertain.

Do not inflate confidence merely because several articles repeat the
same claim. They may all be reporting the same underlying source.

ARTICLES

{json.dumps(
    prepared,
    ensure_ascii=False,
    indent=2,
)}
"""


# ---------------------------------------------------------------------------
# Model call
# ---------------------------------------------------------------------------

def summarise_batch(
    articles: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """
    Summarise one article batch.
    """

    if not articles:
        return []

    client = get_openai_client()

    model = os.getenv(
        "RESEARCH_MODEL",
        DEFAULT_MODEL,
    )

    prompt = build_research_prompt(
        articles
    )

    logger.info(
        "Generating research for %d articles.",
        len(articles),
    )

    response = client.responses.create(
        model=model,
        input=prompt,
    )

    output = response.output_text.strip()

    if not output:
        raise RuntimeError(
            "Research model returned empty output."
        )

    try:
        parsed = json.loads(
            output
        )

    except json.JSONDecodeError as exc:

        logger.error(
            "Research model returned invalid JSON."
        )

        logger.debug(
            "Raw research output: %s",
            output,
        )

        raise RuntimeError(
            "Research model returned invalid JSON."
        ) from exc

    if not isinstance(parsed, dict):
        raise RuntimeError(
            "Research model returned an unexpected structure."
        )

    developments = parsed.get(
        "developments",
        [],
    )

    if not isinstance(
        developments,
        list,
    ):
        raise RuntimeError(
            "Research model returned invalid developments."
        )

    return developments


# ---------------------------------------------------------------------------
# Development normalisation
# ---------------------------------------------------------------------------

def normalise_development(
    development: dict[str, Any],
) -> dict[str, Any]:
    """
    Ensure research records have predictable fields.
    """

    return {
        "headline": development.get(
            "headline",
            "Untitled development",
        ),
        "region": development.get(
            "region",
            "Other",
        ),
        "topic": development.get(
            "topic",
            "other",
        ),
        "what_happened": development.get(
            "what_happened",
            "",
        ),
        "key_actors": development.get(
            "key_actors",
            [],
        ),
        "why_it_matters": development.get(
            "why_it_matters",
            "",
        ),
        "immediate_implications": development.get(
            "immediate_implications",
            [],
        ),
        "long_term_implications": development.get(
            "long_term_implications",
            [],
        ),
        "quantitative_data": development.get(
            "quantitative_data",
            [],
        ),
        "source_assessment": development.get(
            "source_assessment",
            "",
        ),
        "sources": development.get(
            "sources",
            [],
        ),
        "confidence": development.get(
            "confidence",
            0,
        ),
    }


# ---------------------------------------------------------------------------
# Research deduplication
# ---------------------------------------------------------------------------

def development_key(
    development: dict[str, Any],
) -> str:
    """
    Generate a rough key for combining duplicate developments.
    """

    headline = development.get(
        "headline",
        "",
    )

    return " ".join(
        headline.lower().split()
    )


def deduplicate_developments(
    developments: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """
    Remove obvious duplicate research records.

    The research model already performs source-level synthesis, but
    different batches can occasionally describe the same event.
    """

    seen: set[str] = set()

    unique = []

    for development in developments:

        key = development_key(
            development
        )

        if not key:
            continue

        if key in seen:
            continue

        seen.add(key)

        unique.append(
            development
        )

    return unique


# ---------------------------------------------------------------------------
# Research organisation
# ---------------------------------------------------------------------------

def organise_research(
    developments: list[dict[str, Any]],
) -> str:
    """
    Convert structured research into a readable research dossier.

    This is still internal research, not the final newsletter.
    """

    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)

    for development in developments:

        region = development.get(
            "region",
            "Other",
        )

        grouped[
            region
        ].append(
            development
        )

    region_order = [
        "Mexico",
        "United States",
        "Europe",
        "Asia",
        "Other",
    ]

    output = []

    output.append(
        "# THE STRATEGIC REVIEW — RESEARCH DOSSIER"
    )

    output.append(
        "\nThis document contains internal research generated from the "
        "week's selected news articles. It is not the final newsletter."
    )

    for region in region_order:

        region_developments = grouped.get(
            region,
            [],
        )

        if not region_developments:
            continue

        output.append(
            f"\n\n## {region}"
        )

        for development in region_developments:

            output.append(
                f"\n### {development['headline']}"
            )

            output.append(
                f"\n**Topic:** {development['topic']}"
            )

            output.append(
                f"\n**Confidence:** "
                f"{development['confidence']}/100"
            )

            output.append(
                "\n\n**What happened**\n"
                + development["what_happened"]
            )

            output.append(
                "\n\n**Key actors**\n"
                + ", ".join(
                    development["key_actors"]
                )
            )

            output.append(
                "\n\n**Why it matters**\n"
                + development["why_it_matters"]
            )

            immediate = development[
                "immediate_implications"
            ]

            if immediate:

                output.append(
                    "\n\n**Immediate implications**"
                )

                for item in immediate:
                    output.append(
                        f"\n- {item}"
                    )

            long_term = development[
                "long_term_implications"
            ]

            if long_term:

                output.append(
                    "\n\n**Long-term implications**"
                )

                for item in long_term:
                    output.append(
                        f"\n- {item}"
                    )

            quantitative = development[
                "quantitative_data"
            ]

            if quantitative:

                output.append(
                    "\n\n**Quantitative data**"
                )

                for item in quantitative:

                    metric = item.get(
                        "metric",
                        "",
                    )

                    value = item.get(
                        "value",
                        "",
                    )

                    unit = item.get(
                        "unit",
                        "",
                    )

                    date = item.get(
                        "date",
                        "",
                    )

                    source = item.get(
                        "source",
                        "",
                    )

                    output.append(
                        f"\n- {metric}: {value} {unit}"
                        f" ({date}; {source})"
                    )

            sources = development[
                "sources"
            ]

            if sources:

                output.append(
                    "\n\n**Sources**"
                )

                for source in sources:

                    publication = source.get(
                        "publication",
                        "Unknown",
                    )

                    title = source.get(
                        "title",
                        "",
                    )

                    url = source.get(
                        "url",
                        "",
                    )

                    output.append(
                        f"\n- {publication}: "
                        f"{title} — {url}"
                    )

    return "\n".join(
        output
    )


# ---------------------------------------------------------------------------
# Public function
# ---------------------------------------------------------------------------

def summarise_articles(
    articles: list[dict[str, Any]],
) -> str:
    """
    Main public entry point.

    Takes strategically relevant articles and returns a structured
    research dossier in Markdown.
    """

    if not articles:
        return ""

    batches = build_article_batches(
        articles
    )

    logger.info(
        "Research stage: %d articles across %d batches.",
        len(articles),
        len(batches),
    )

    all_developments = []

    for index, batch in enumerate(
        batches,
        start=1,
    ):

        logger.info(
            "Processing research batch %d/%d.",
            index,
            len(batches),
        )

        developments = summarise_batch(
            batch
        )

        for development in developments:

            all_developments.append(
                normalise_development(
                    development
                )
            )

    all_developments = deduplicate_developments(
        all_developments
    )

    logger.info(
        "Research stage produced %d developments.",
        len(all_developments),
    )

    if not all_developments:
        raise RuntimeError(
            "Research stage produced no developments."
        )

    return organise_research(
        all_developments
    )
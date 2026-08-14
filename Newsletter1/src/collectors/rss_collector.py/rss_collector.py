```python
"""
RSS/Atom news collector for The Strategic Review.

Responsibilities:
- Fetch configured RSS/Atom feeds.
- Parse and normalise article metadata.
- Clean HTML from article summaries.
- Normalise publication dates.
- Remove duplicate stories.
- Fail gracefully when an individual source is unavailable.

The collector is intentionally independent from the AI layer.
"""

from __future__ import annotations

import hashlib
import logging
import re
from datetime import datetime, timezone
from html import unescape
from typing import Any

import feedparser
from bs4 import BeautifulSoup
from dateutil import parser as date_parser

from .source_list import get_sources


logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

DEFAULT_ARTICLES_PER_SOURCE = 15

# RSS feeds sometimes contain tracking parameters or fragments.
# These are removed before duplicate detection.
TRACKING_PARAMETERS = {
    "utm_source",
    "utm_medium",
    "utm_campaign",
    "utm_term",
    "utm_content",
    "ref",
    "source",
}


# ---------------------------------------------------------------------------
# Text utilities
# ---------------------------------------------------------------------------

def clean_html(text: str | None) -> str:
    """
    Convert HTML-containing RSS text into clean plain text.
    """

    if not text:
        return ""

    text = unescape(text)

    soup = BeautifulSoup(
        text,
        "html.parser",
    )

    text = soup.get_text(
        separator=" ",
        strip=True,
    )

    # Collapse repeated whitespace.
    text = re.sub(
        r"\s+",
        " ",
        text,
    )

    return text.strip()


def truncate_text(
    text: str,
    maximum_length: int = 1200,
) -> str:
    """
    Limit article summaries to a reasonable size.

    This keeps the amount of text passed to the AI pipeline under control.
    """

    if len(text) <= maximum_length:
        return text

    truncated = text[:maximum_length]

    # Prefer ending at a word boundary.
    last_space = truncated.rfind(" ")

    if last_space > 0:
        truncated = truncated[:last_space]

    return truncated.rstrip() + "..."


# ---------------------------------------------------------------------------
# Date utilities
# ---------------------------------------------------------------------------

def parse_publication_date(
    entry: Any,
) -> str | None:
    """
    Extract and normalise an RSS entry's publication date.

    Returns an ISO-8601 UTC timestamp where possible.
    """

    candidate_fields = (
        "published",
        "updated",
        "created",
        "date",
    )

    for field in candidate_fields:

        raw_value = entry.get(field)

        if not raw_value:
            continue

        try:
            parsed = date_parser.parse(
                raw_value
            )

            if parsed.tzinfo is None:
                parsed = parsed.replace(
                    tzinfo=timezone.utc
                )

            parsed = parsed.astimezone(
                timezone.utc
            )

            return parsed.isoformat()

        except (
            ValueError,
            TypeError,
            OverflowError,
        ):
            continue

    # Some feeds expose a parsed struct_time.
    if entry.get("published_parsed"):

        try:
            parsed = datetime(
                *entry.published_parsed[:6],
                tzinfo=timezone.utc,
            )

            return parsed.isoformat()

        except (
            ValueError,
            TypeError,
        ):
            pass

    return None


# ---------------------------------------------------------------------------
# URL utilities
# ---------------------------------------------------------------------------

def normalise_url(url: str | None) -> str:
    """
    Normalise a URL sufficiently for duplicate detection.

    We intentionally avoid aggressively rewriting URLs because some
    publishers use meaningful query parameters.
    """

    if not url:
        return ""

    url = url.strip()

    # Remove URL fragments.
    url = url.split("#", 1)[0]

    # Remove common tracking query parameters.
    if "?" in url:

        base, query = url.split(
            "?",
            1,
        )

        parameters = []

        for parameter in query.split("&"):

            if "=" in parameter:
                key, value = parameter.split(
                    "=",
                    1,
                )
            else:
                key = parameter
                value = ""

            if key.lower() in TRACKING_PARAMETERS:
                continue

            parameters.append(
                f"{key}={value}"
            )

        if parameters:
            url = (
                base
                + "?"
                + "&".join(parameters)
            )
        else:
            url = base

    return url


# ---------------------------------------------------------------------------
# Duplicate detection
# ---------------------------------------------------------------------------

def article_fingerprint(
    article: dict,
) -> str:
    """
    Generate a stable fingerprint for an article.

    URL is preferred. Title is used as a fallback.
    """

    url = normalise_url(
        article.get("url")
    )

    if url:
        source = url.lower()

    else:
        source = (
            article.get("title", "")
            .strip()
            .lower()
        )

    return hashlib.sha256(
        source.encode("utf-8")
    ).hexdigest()


def remove_duplicates(
    articles: list[dict],
) -> list[dict]:
    """
    Remove duplicate articles while preserving order.
    """

    seen: set[str] = set()
    unique_articles: list[dict] = []

    for article in articles:

        fingerprint = article_fingerprint(
            article
        )

        if fingerprint in seen:
            continue

        seen.add(fingerprint)

        unique_articles.append(
            article
        )

    return unique_articles


# ---------------------------------------------------------------------------
# Feed parsing
# ---------------------------------------------------------------------------

def parse_feed(
    source: dict,
    articles_per_source: int = DEFAULT_ARTICLES_PER_SOURCE,
) -> list[dict]:
    """
    Fetch and parse one RSS/Atom feed.

    Errors are logged and returned as an empty list so that one broken
    source does not stop the entire newsletter.
    """

    source_name = source["name"]
    feed_url = source["url"]

    logger.info(
        "Fetching: %s",
        source_name,
    )

    try:
        feed = feedparser.parse(
            feed_url
        )

    except Exception:
        logger.exception(
            "Failed to parse feed: %s",
            source_name,
        )
        return []

    # feedparser does not always raise exceptions for failed requests.
    if getattr(feed, "bozo", False):

        exception = getattr(
            feed,
            "bozo_exception",
            None,
        )

        logger.warning(
            "Feed warning for %s: %s",
            source_name,
            exception,
        )

    entries = getattr(
        feed,
        "entries",
        [],
    )

    if not entries:

        logger.warning(
            "No entries found for %s",
            source_name,
        )

        return []

    articles: list[dict] = []

    for entry in entries[
        :articles_per_source
    ]:

        title = clean_html(
            entry.get("title", "")
        )

        if not title:
            continue

        summary = clean_html(
            entry.get("summary")
            or entry.get("description")
            or "",
        )

        summary = truncate_text(
            summary
        )

        url = normalise_url(
            entry.get("link", "")
        )

        published = parse_publication_date(
            entry
        )

        article = {
            "title": title,
            "summary": summary,
            "url": url,
            "source": source_name,
            "category": source.get(
                "category",
                "global",
            ),
            "region": source.get(
                "region",
                "global",
            ),
            "source_priority": source.get(
                "priority",
                3,
            ),
            "published": published,
            "collected_at": datetime.now(
                timezone.utc
            ).isoformat(),
        }

        articles.append(article)

    logger.info(
        "%s: %d usable articles",
        source_name,
        len(articles),
    )

    return articles


# ---------------------------------------------------------------------------
# Public collector
# ---------------------------------------------------------------------------

def collect_articles(
    articles_per_source: int = DEFAULT_ARTICLES_PER_SOURCE,
) -> list[dict]:
    """
    Collect articles from all configured sources.

    Returns:
        A deduplicated list of normalised article dictionaries.
    """

    sources = get_sources()

    all_articles: list[dict] = []

    logger.info(
        "Starting collection from %d sources.",
        len(sources),
    )

    for source in sources:

        articles = parse_feed(
            source,
            articles_per_source=articles_per_source,
        )

        all_articles.extend(
            articles
        )

    unique_articles = remove_duplicates(
        all_articles
    )

    logger.info(
        "Collection complete: %d raw articles → %d unique articles.",
        len(all_articles),
        len(unique_articles),
    )

    return unique_articles


# ---------------------------------------------------------------------------
# Optional command-line test
# ---------------------------------------------------------------------------

if __name__ == "__main__":

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
    )

    articles = collect_articles()

    print(
        f"\nCollected {len(articles)} unique articles.\n"
    )

    for article in articles[:10]:

        print(
            f"[{article['source']}] "
            f"{article['title']}"
        )

        print(
            article["url"]
        )

        print()
```

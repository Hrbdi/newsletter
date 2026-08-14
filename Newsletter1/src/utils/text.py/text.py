"""
Text-processing utilities for The Strategic Review.

These helpers are deliberately lightweight. They are used throughout the
pipeline for cleaning, normalising, truncating, deduplicating and formatting
text before it is passed between research, AI and newsletter-generation
components.
"""

from __future__ import annotations

import html
import re
import unicodedata
from collections.abc import Iterable


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

DEFAULT_MAX_WORDS = 250

DEFAULT_MAX_CHARACTERS = 2_000

WHITESPACE_PATTERN = re.compile(
    r"\s+"
)

HTML_TAG_PATTERN = re.compile(
    r"<[^>]+>"
)

URL_PATTERN = re.compile(
    r"https?://\S+|www\.\S+",
    re.IGNORECASE,
)

MULTIPLE_PUNCTUATION_PATTERN = re.compile(
    r"([!?.,])\1{2,}"
)


# ---------------------------------------------------------------------------
# Basic cleaning
# ---------------------------------------------------------------------------

def clean_text(
    text: str | None,
) -> str:
    """
    Perform basic text cleaning.

    Operations include:

    - converting None to an empty string;
    - decoding HTML entities;
    - removing HTML tags;
    - normalising Unicode;
    - normalising whitespace;
    - removing leading/trailing whitespace.
    """

    if not text:
        return ""

    text = html.unescape(
        str(text)
    )

    text = HTML_TAG_PATTERN.sub(
        " ",
        text,
    )

    text = unicodedata.normalize(
        "NFKC",
        text,
    )

    text = WHITESPACE_PATTERN.sub(
        " ",
        text,
    )

    return text.strip()


def normalise_text(
    text: str | None,
) -> str:
    """
    Normalise text for comparisons and matching.

    This is more aggressive than clean_text and is intended primarily for
    deduplication and similarity checks.
    """

    cleaned = clean_text(
        text
    )

    cleaned = cleaned.lower()

    cleaned = unicodedata.normalize(
        "NFKD",
        cleaned,
    )

    cleaned = "".join(
        character
        for character in cleaned
        if not unicodedata.combining(
            character
        )
    )

    cleaned = re.sub(
        r"[^\w\s]",
        " ",
        cleaned,
    )

    cleaned = WHITESPACE_PATTERN.sub(
        " ",
        cleaned,
    )

    return cleaned.strip()


# ---------------------------------------------------------------------------
# HTML and URL handling
# ---------------------------------------------------------------------------

def strip_html(
    text: str | None,
) -> str:
    """
    Remove HTML markup while preserving readable text.
    """

    if not text:
        return ""

    text = html.unescape(
        str(text)
    )

    text = HTML_TAG_PATTERN.sub(
        " ",
        text,
    )

    return WHITESPACE_PATTERN.sub(
        " ",
        text,
    ).strip()


def remove_urls(
    text: str | None,
) -> str:
    """
    Remove URLs from text.
    """

    if not text:
        return ""

    return URL_PATTERN.sub(
        "",
        text,
    ).strip()


def escape_html(
    text: str | None,
) -> str:
    """
    Escape text for safe insertion into HTML.
    """

    if text is None:
        return ""

    return html.escape(
        str(text),
        quote=True,
    )


# ---------------------------------------------------------------------------
# Word and character counts
# ---------------------------------------------------------------------------

def word_count(
    text: str | None,
) -> int:
    """
    Count whitespace-separated words.
    """

    cleaned = clean_text(
        text
    )

    if not cleaned:
        return 0

    return len(
        cleaned.split()
    )


def character_count(
    text: str | None,
) -> int:
    """
    Count characters after basic cleaning.
    """

    return len(
        clean_text(
            text
        )
    )


# ---------------------------------------------------------------------------
# Truncation
# ---------------------------------------------------------------------------

def truncate_words(
    text: str | None,
    max_words: int = DEFAULT_MAX_WORDS,
    suffix: str = "…",
) -> str:
    """
    Truncate text to a maximum number of words.

    Attempts to avoid cutting the text in the middle of a sentence when the
    truncated section is reasonably close to a sentence boundary.
    """

    cleaned = clean_text(
        text
    )

    if not cleaned:
        return ""

    if max_words <= 0:
        return ""

    words = cleaned.split()

    if len(words) <= max_words:
        return cleaned

    truncated = " ".join(
        words[:max_words]
    )

    # Look for a sentence-ending boundary near the end of the truncated
    # section. This makes newsletter previews read more naturally.
    sentence_positions = [
        position
        for position, character
        in enumerate(truncated)
        if character in ".!?"
    ]

    if sentence_positions:

        last_position = sentence_positions[-1]

        minimum_length = max(
            50,
            int(
                len(truncated)
                * 0.65
            ),
        )

        if last_position >= minimum_length:

            truncated = truncated[
                :last_position + 1
            ]

            return truncated

    return (
        truncated.rstrip(
            " ,;:-"
        )
        + suffix
    )


def truncate_characters(
    text: str | None,
    max_characters: int = DEFAULT_MAX_CHARACTERS,
    suffix: str = "…",
) -> str:
    """
    Truncate text to a maximum character length without splitting a word
    where possible.
    """

    cleaned = clean_text(
        text
    )

    if not cleaned:
        return ""

    if max_characters <= 0:
        return ""

    if len(cleaned) <= max_characters:
        return cleaned

    if len(suffix) >= max_characters:
        return suffix[
            :max_characters
        ]

    limit = (
        max_characters
        - len(suffix)
    )

    truncated = cleaned[
        :limit
    ]

    # Prefer a word boundary.
    if " " in truncated:

        truncated = truncated.rsplit(
            " ",
            1,
        )[0]

    return (
        truncated.rstrip(
            " ,;:-"
        )
        + suffix
    )


# ---------------------------------------------------------------------------
# Sentence handling
# ---------------------------------------------------------------------------

def split_sentences(
    text: str | None,
) -> list[str]:
    """
    Split text into approximate sentences.

    This is intentionally lightweight and does not attempt full NLP
    sentence-tokenisation.
    """

    cleaned = clean_text(
        text
    )

    if not cleaned:
        return []

    parts = re.split(
        r"(?<=[.!?])\s+(?=[A-Z0-9\"“‘])",
        cleaned,
    )

    return [
        part.strip()
        for part in parts
        if part.strip()
    ]


def first_sentence(
    text: str | None,
) -> str:
    """
    Return the first sentence from a text block.
    """

    sentences = split_sentences(
        text
    )

    if not sentences:
        return clean_text(
            text
        )

    return sentences[0]


# ---------------------------------------------------------------------------
# Title handling
# ---------------------------------------------------------------------------

def clean_title(
    title: str | None,
) -> str:
    """
    Clean and normalise an article title.
    """

    title = clean_text(
        title
    )

    if not title:
        return ""

    title = MULTIPLE_PUNCTUATION_PATTERN.sub(
        r"\1",
        title,
    )

    return title.strip(
        " -–—:|"
    )


def title_case_safe(
    title: str | None,
) -> str:
    """
    Apply conservative title casing.

    This avoids blindly applying Python's .title(), which tends to damage
    acronyms and proper nouns.
    """

    title = clean_title(
        title
    )

    if not title:
        return ""

    words = title.split()

    if not words:
        return ""

    small_words = {
        "a",
        "an",
        "and",
        "as",
        "at",
        "by",
        "for",
        "in",
        "of",
        "on",
        "or",
        "the",
        "to",
        "via",
    }

    result: list[str] = []

    for index, word in enumerate(
        words
    ):

        if (
            index != 0
            and index != len(words) - 1
            and word.lower()
            in small_words
        ):

            result.append(
                word.lower()
            )

            continue

        if word.isupper() and len(
            word
        ) <= 6:

            result.append(
                word
            )

            continue

        result.append(
            word[:1].upper()
            + word[1:]
        )

    return " ".join(
        result
    )


# ---------------------------------------------------------------------------
# Deduplication
# ---------------------------------------------------------------------------

def deduplicate_strings(
    values: Iterable[str | None],
) -> list[str]:
    """
    Remove duplicate strings while preserving original order.

    Comparison is case-insensitive and punctuation-insensitive.
    """

    seen: set[str] = set()

    result: list[str] = []

    for value in values:

        cleaned = clean_text(
            value
        )

        if not cleaned:
            continue

        key = normalise_text(
            cleaned
        )

        if key in seen:
            continue

        seen.add(
            key
        )

        result.append(
            cleaned
        )

    return result


def deduplicate_articles(
    articles: Iterable[dict],
) -> list[dict]:
    """
    Deduplicate article dictionaries.

    The function primarily uses article URLs. If a URL is unavailable,
    it falls back to title + source.
    """

    seen: set[str] = set()

    result: list[dict] = []

    for article in articles:

        if not isinstance(
            article,
            dict,
        ):
            continue

        url = clean_text(
            article.get(
                "url"
            )
        )

        title = clean_text(
            article.get(
                "title"
            )
        )

        source = clean_text(
            article.get(
                "source"
            )
        )

        if url:

            key = (
                "url:"
                + normalise_text(
                    url
                )
            )

        else:

            key = (
                "article:"
                + normalise_text(
                    title
                )
                + "|"
                + normalise_text(
                    source
                )
            )

        if key in seen:
            continue

        seen.add(
            key
        )

        result.append(
            article
        )

    return result


# ---------------------------------------------------------------------------
# Similarity
# ---------------------------------------------------------------------------

def text_tokens(
    text: str | None,
) -> set[str]:
    """
    Return a normalised set of meaningful tokens.
    """

    normalised = normalise_text(
        text
    )

    if not normalised:
        return set()

    stop_words = {
        "a",
        "an",
        "and",
        "are",
        "as",
        "at",
        "be",
        "by",
        "for",
        "from",
        "has",
        "in",
        "is",
        "it",
        "of",
        "on",
        "or",
        "that",
        "the",
        "this",
        "to",
        "was",
        "were",
        "with",
    }

    return {
        token
        for token
        in normalised.split()
        if token not in stop_words
    }


def jaccard_similarity(
    first: str | None,
    second: str | None,
) -> float:
    """
    Calculate approximate Jaccard similarity between two texts.
    """

    first_tokens = text_tokens(
        first
    )

    second_tokens = text_tokens(
        second
    )

    if not first_tokens and not second_tokens:
        return 1.0

    if not first_tokens or not second_tokens:
        return 0.0

    intersection = (
        first_tokens
        & second_tokens
    )

    union = (
        first_tokens
        | second_tokens
    )

    return len(
        intersection
    ) / len(
        union
    )


# ---------------------------------------------------------------------------
# List formatting
# ---------------------------------------------------------------------------

def format_list(
    items: Iterable[str],
    conjunction: str = "and",
) -> str:
    """
    Format a collection of items as natural-language prose.

    Examples:

        ["Mexico"] -> "Mexico"

        ["Mexico", "US"] -> "Mexico and US"

        ["Mexico", "US", "Canada"]
            -> "Mexico, US and Canada"
    """

    cleaned = deduplicate_strings(
        items
    )

    if not cleaned:
        return ""

    if len(cleaned) == 1:
        return cleaned[0]

    if len(cleaned) == 2:

        return (
            f"{cleaned[0]} "
            f"{conjunction} "
            f"{cleaned[1]}"
        )

    return (
        ", ".join(
            cleaned[:-1]
        )
        + f" {conjunction} "
        + cleaned[-1]
    )


def bullet_list(
    items: Iterable[str],
) -> str:
    """
    Convert strings into a Markdown bullet list.
    """

    cleaned = deduplicate_strings(
        items
    )

    return "\n".join(
        f"- {item}"
        for item in cleaned
    )


# ---------------------------------------------------------------------------
# Source formatting
# ---------------------------------------------------------------------------

def format_source(
    source: str | None,
    url: str | None = None,
) -> str:
    """
    Format a source name and optional URL for newsletter output.

    The returned value is Markdown-friendly and can also be adapted by the
    HTML renderer later.
    """

    source = clean_text(
        source
    )

    url = clean_text(
        url
    )

    if not source:
        return ""

    if not url:
        return source

    return (
        f"[{source}]({url})"
    )


# ---------------------------------------------------------------------------
# Text extraction from article dictionaries
# ---------------------------------------------------------------------------

def article_text(
    article: dict,
) -> str:
    """
    Combine the most useful textual fields from an article record.

    This is useful when passing an article into similarity checks or AI
    processing.
    """

    fields = (
        "title",
        "description",
        "summary",
        "content",
    )

    parts: list[str] = []

    for field_name in fields:

        value = article.get(
            field_name
        )

        if value:

            cleaned = clean_text(
                str(value)
            )

            if cleaned:

                parts.append(
                    cleaned
                )

    return "\n\n".join(
        parts
    )


# ---------------------------------------------------------------------------
# Editorial helpers
# ---------------------------------------------------------------------------

def ensure_period(
    text: str | None,
) -> str:
    """
    Ensure prose ends with sentence punctuation.
    """

    cleaned = clean_text(
        text
    )

    if not cleaned:
        return ""

    if cleaned[-1] in ".!?":

        return cleaned

    return cleaned + "."


def remove_leading_bullet(
    text: str | None,
) -> str:
    """
    Remove common bullet/list prefixes from a line.
    """

    if not text:
        return ""

    return re.sub(
        r"^\s*(?:[-*•]|\d+[.)])\s+",
        "",
        str(text),
    ).strip()


def clean_lines(
    lines: Iterable[str | None],
) -> list[str]:
    """
    Clean a sequence of lines and remove empty entries.
    """

    result: list[str] = []

    for line in lines:

        cleaned = clean_text(
            line
        )

        if cleaned:

            result.append(
                cleaned
            )

    return result


# ---------------------------------------------------------------------------
# Prompt safety / formatting
# ---------------------------------------------------------------------------

def limit_prompt_text(
    text: str | None,
    max_words: int = 2_000,
) -> str:
    """
    Limit a piece of source material before sending it to an AI model.

    This is primarily a cost and context-window safeguard.
    """

    return truncate_words(
        text,
        max_words=max_words,
    )


def quote_for_prompt(
    text: str | None,
) -> str:
    """
    Wrap source material in a clearly labelled block for AI prompts.

    This helps distinguish source material from instructions.
    """

    cleaned = clean_text(
        text
    )

    if not cleaned:
        return ""

    return (
        "<source_material>\n"
        + cleaned
        + "\n</source_material>"
    )


# ---------------------------------------------------------------------------
# Export helpers
# ---------------------------------------------------------------------------

__all__ = [
    "clean_text",
    "normalise_text",
    "strip_html",
    "remove_urls",
    "escape_html",
    "word_count",
    "character_count",
    "truncate_words",
    "truncate_characters",
    "split_sentences",
    "first_sentence",
    "clean_title",
    "title_case_safe",
    "deduplicate_strings",
    "deduplicate_articles",
    "text_tokens",
    "jaccard_similarity",
    "format_list",
    "bullet_list",
    "format_source",
    "article_text",
    "ensure_period",
    "remove_leading_bullet",
    "clean_lines",
    "limit_prompt_text",
    "quote_for_prompt",
]
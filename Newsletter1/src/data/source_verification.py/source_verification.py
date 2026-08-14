"""
Source verification and citation utilities for The Strategic Review.

This module provides a lightweight verification layer between research
collection and newsletter generation.

The goal is not to independently fact-check every article. Instead, it
ensures that:

- every research item has an identifiable source;
- URLs are valid and normalised;
- publication information is preserved;
- duplicate articles can be detected;
- sources can be grouped by publication;
- citations can be generated consistently;
- unsupported claims are easier to detect before publication.

The AI should never be allowed to invent a source URL.
"""

from __future__ import annotations

import hashlib
import logging
import re
from dataclasses import asdict, dataclass, field
from datetime import datetime
from typing import Any
from urllib.parse import urlparse


logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

SUPPORTED_SOURCE_DOMAINS = {
    "nytimes.com",
    "www.nytimes.com",
    "economist.com",
    "www.economist.com",
    "theguardian.com",
    "www.theguardian.com",
    "ground.news",
    "www.ground.news",
}

MIN_HEADLINE_LENGTH = 8

MAX_HEADLINE_LENGTH = 500

MAX_DESCRIPTION_LENGTH = 5000


# ---------------------------------------------------------------------------
# Data structures
# ---------------------------------------------------------------------------

@dataclass
class SourceRecord:
    """
    Represents one source/article used by the newsletter.
    """

    title: str

    url: str

    publisher: str

    published_at: str | None = None

    author: str | None = None

    description: str | None = None

    source_type: str = "article"

    accessed_at: str = field(
        default_factory=lambda: datetime.utcnow().isoformat()
    )

    verified: bool = False

    verification_notes: list[str] = field(
        default_factory=list
    )

    metadata: dict[str, Any] = field(
        default_factory=dict
    )


@dataclass
class VerificationResult:
    """
    Result of verifying a source record.
    """

    valid: bool

    source: SourceRecord

    errors: list[str] = field(
        default_factory=list
    )

    warnings: list[str] = field(
        default_factory=list
    )


# ---------------------------------------------------------------------------
# URL handling
# ---------------------------------------------------------------------------

def is_valid_url(
    url: str,
) -> bool:
    """
    Perform basic URL validation.

    This deliberately does not make a network request. Network
    verification is handled separately so the validation layer remains
    fast and predictable.
    """

    if not url:
        return False

    url = url.strip()

    try:

        parsed = urlparse(
            url
        )

    except ValueError:

        return False

    if parsed.scheme not in {
        "http",
        "https",
    }:

        return False

    if not parsed.netloc:

        return False

    return True


def normalise_url(
    url: str,
) -> str:
    """
    Normalise a URL without changing its destination.
    """

    if not url:
        return ""

    url = url.strip()

    # Remove accidental surrounding punctuation.
    url = url.strip(
        " <>\"'"
    )

    # Remove a trailing full stop that was accidentally included in prose.
    if url.endswith("."):

        url = url[:-1]

    return url


def get_domain(
    url: str,
) -> str:
    """
    Extract the hostname from a URL.
    """

    if not url:
        return ""

    try:

        return (
            urlparse(
                url
            )
            .netloc
            .lower()
            .split(":")[0]
        )

    except ValueError:

        return ""


def get_root_domain(
    url: str,
) -> str:
    """
    Extract the approximate root domain.

    This is intentionally simple and sufficient for the publications
    used by this project.
    """

    domain = get_domain(
        url
    )

    if domain.startswith(
        "www."
    ):

        domain = domain[4:]

    return domain


# ---------------------------------------------------------------------------
# Publisher detection
# ---------------------------------------------------------------------------

PUBLISHER_MAP = {
    "nytimes.com": "The New York Times",
    "economist.com": "The Economist",
    "theguardian.com": "The Guardian",
    "ground.news": "Ground News",
}


def detect_publisher(
    url: str,
) -> str | None:
    """
    Determine the publisher from a URL.
    """

    domain = get_root_domain(
        url
    )

    return PUBLISHER_MAP.get(
        domain
    )


def is_preferred_source(
    url: str,
) -> bool:
    """
    Determine whether a URL belongs to one of the project's preferred
    publications.
    """

    domain = get_domain(
        url
    )

    return domain in SUPPORTED_SOURCE_DOMAINS


# ---------------------------------------------------------------------------
# Source identifiers
# ---------------------------------------------------------------------------

def create_source_id(
    source: SourceRecord,
) -> str:
    """
    Create a stable identifier for a source.

    The URL is the primary identifier because article titles can change
    slightly between research systems.
    """

    canonical = (
        normalise_url(
            source.url
        )
        .lower()
    )

    return hashlib.sha256(
        canonical.encode(
            "utf-8"
        )
    ).hexdigest()[:16]


def create_claim_id(
    claim: str,
) -> str:
    """
    Create a stable identifier for a research claim.
    """

    normalised = re.sub(
        r"\s+",
        " ",
        claim.strip().lower(),
    )

    return hashlib.sha256(
        normalised.encode(
            "utf-8"
        )
    ).hexdigest()[:16]


# ---------------------------------------------------------------------------
# Source record creation
# ---------------------------------------------------------------------------

def create_source_record(
    title: str,
    url: str,
    publisher: str | None = None,
    published_at: str | None = None,
    author: str | None = None,
    description: str | None = None,
    source_type: str = "article",
    metadata: dict[str, Any] | None = None,
) -> SourceRecord:
    """
    Create a standardised SourceRecord.
    """

    url = normalise_url(
        url
    )

    detected = detect_publisher(
        url
    )

    final_publisher = (
        publisher
        or detected
        or "Unknown"
    )

    if description:

        description = (
            description.strip()
            [:MAX_DESCRIPTION_LENGTH]
        )

    return SourceRecord(
        title=title.strip(),
        url=url,
        publisher=final_publisher,
        published_at=published_at,
        author=author,
        description=description,
        source_type=source_type,
        metadata=metadata or {},
    )


# ---------------------------------------------------------------------------
# Individual source verification
# ---------------------------------------------------------------------------

def verify_source(
    source: SourceRecord,
) -> VerificationResult:
    """
    Verify the internal consistency of a source record.
    """

    errors: list[str] = []

    warnings: list[str] = []

    source.url = normalise_url(
        source.url
    )

    # ---------------------------------------------------------------
    # Title
    # ---------------------------------------------------------------

    if not source.title.strip():

        errors.append(
            "Source has no title."
        )

    elif len(
        source.title.strip()
    ) < MIN_HEADLINE_LENGTH:

        warnings.append(
            "Source title is unusually short."
        )

    elif len(
        source.title
    ) > MAX_HEADLINE_LENGTH:

        warnings.append(
            "Source title is unusually long."
        )

    # ---------------------------------------------------------------
    # URL
    # ---------------------------------------------------------------

    if not is_valid_url(
        source.url
    ):

        errors.append(
            "Source URL is invalid."
        )

    # ---------------------------------------------------------------
    # Publisher
    # ---------------------------------------------------------------

    if (
        not source.publisher
        or source.publisher.strip()
        == ""
    ):

        errors.append(
            "Source has no publisher."
        )

    elif source.publisher == "Unknown":

        warnings.append(
            "Publisher could not be automatically identified."
        )

    # ---------------------------------------------------------------
    # Date
    # ---------------------------------------------------------------

    if source.published_at:

        parsed_date = parse_date(
            source.published_at
        )

        if parsed_date is None:

            warnings.append(
                "Publication date could not be parsed."
            )

    else:

        warnings.append(
            "Publication date is missing."
        )

    # ---------------------------------------------------------------
    # Final result
    # ---------------------------------------------------------------

    valid = (
        len(errors)
        == 0
    )

    source.verified = valid

    source.verification_notes = (
        errors + warnings
    )

    return VerificationResult(
        valid=valid,
        source=source,
        errors=errors,
        warnings=warnings,
    )


# ---------------------------------------------------------------------------
# Date handling
# ---------------------------------------------------------------------------

def parse_date(
    value: str,
) -> datetime | None:
    """
    Parse common publication-date formats.
    """

    if not value:
        return None

    value = value.strip()

    formats = [
        "%Y-%m-%d",
        "%Y-%m-%dT%H:%M:%S",
        "%Y-%m-%dT%H:%M:%SZ",
        "%Y-%m-%dT%H:%M:%S%z",
        "%d/%m/%Y",
        "%m/%d/%Y",
        "%d-%m-%Y",
    ]

    for fmt in formats:

        try:

            return datetime.strptime(
                value,
                fmt,
            )

        except ValueError:

            continue

    # Try ISO parser as a final option.
    try:

        return datetime.fromisoformat(
            value.replace(
                "Z",
                "+00:00",
            )
        )

    except ValueError:

        return None


# ---------------------------------------------------------------------------
# Batch verification
# ---------------------------------------------------------------------------

def verify_sources(
    sources: list[SourceRecord],
) -> list[VerificationResult]:
    """
    Verify a collection of source records.
    """

    results: list[
        VerificationResult
    ] = []

    for source in sources:

        try:

            result = verify_source(
                source
            )

            results.append(
                result
            )

        except Exception:

            logger.exception(
                "Unexpected error while verifying source: %s",
                source.url,
            )

            results.append(
                VerificationResult(
                    valid=False,
                    source=source,
                    errors=[
                        "Unexpected verification error."
                    ],
                )
            )

    return results


# ---------------------------------------------------------------------------
# Duplicate detection
# ---------------------------------------------------------------------------

def find_duplicate_sources(
    sources: list[SourceRecord],
) -> list[list[SourceRecord]]:
    """
    Find sources that appear more than once.

    Sources are considered duplicates when their normalised URLs match.
    """

    groups: dict[
        str,
        list[SourceRecord],
    ] = {}

    for source in sources:

        url = normalise_url(
            source.url
        ).lower()

        if not url:
            continue

        groups.setdefault(
            url,
            [],
        ).append(
            source
        )

    return [
        group
        for group in groups.values()
        if len(group) > 1
    ]


def remove_duplicate_sources(
    sources: list[SourceRecord],
) -> list[SourceRecord]:
    """
    Return sources with duplicate URLs removed.
    """

    seen: set[str] = set()

    unique: list[
        SourceRecord
    ] = []

    for source in sources:

        key = normalise_url(
            source.url
        ).lower()

        if not key:
            continue

        if key in seen:
            continue

        seen.add(
            key
        )

        unique.append(
            source
        )

    return unique


# ---------------------------------------------------------------------------
# Source grouping
# ---------------------------------------------------------------------------

def group_sources_by_publisher(
    sources: list[SourceRecord],
) -> dict[
    str,
    list[SourceRecord],
]:
    """
    Group sources by publication.
    """

    groups: dict[
        str,
        list[SourceRecord],
    ] = {}

    for source in sources:

        publisher = (
            source.publisher
            or "Unknown"
        )

        groups.setdefault(
            publisher,
            [],
        ).append(
            source
        )

    return groups


# ---------------------------------------------------------------------------
# Source quality
# ---------------------------------------------------------------------------

def calculate_source_quality(
    source: SourceRecord,
) -> float:
    """
    Calculate a simple 0-100 source-quality score.

    This is NOT a measure of journalistic quality. It measures whether
    the source is sufficiently documented for our editorial workflow.
    """

    score = 0.0

    if source.title.strip():

        score += 20

    if is_valid_url(
        source.url
    ):

        score += 25

    if source.publisher.strip():

        score += 20

    if (
        source.publisher
        != "Unknown"
    ):

        score += 10

    if source.published_at:

        score += 10

    if source.author:

        score += 5

    if source.description:

        score += 5

    if is_preferred_source(
        source.url
    ):

        score += 5

    return min(
        score,
        100,
    )


# ---------------------------------------------------------------------------
# Citation formatting
# ---------------------------------------------------------------------------

def format_short_citation(
    source: SourceRecord,
) -> str:
    """
    Format a compact inline citation.
    """

    publisher = (
        source.publisher
        or "Unknown source"
    )

    if source.published_at:

        parsed = parse_date(
            source.published_at
        )

        if parsed:

            return (
                f"{publisher} "
                f"({parsed.strftime('%d %b %Y')})"
            )

    return publisher


def format_source_citation(
    source: SourceRecord,
) -> str:
    """
    Format a full Markdown citation.

    The newsletter renderer can later convert this into HTML.
    """

    publisher = (
        source.publisher
        or "Unknown source"
    )

    title = (
        source.title.strip()
        or "Untitled article"
    )

    if is_valid_url(
        source.url
    ):

        citation = (
            f"[{title}]"
            f"({source.url})"
            f" — {publisher}"
        )

    else:

        citation = (
            f"{title} — "
            f"{publisher}"
        )

    if source.published_at:

        parsed = parse_date(
            source.published_at
        )

        if parsed:

            citation += (
                f", "
                f"{parsed.strftime('%d %b %Y')}"
            )

    return citation


def format_sources_section(
    sources: list[SourceRecord],
) -> str:
    """
    Generate the Sources section for the newsletter.
    """

    unique_sources = (
        remove_duplicate_sources(
            sources
        )
    )

    if not unique_sources:

        return (
            "## Sources\n\n"
            "No sources were recorded."
        )

    lines = [
        "## Sources",
        "",
    ]

    for source in unique_sources:

        lines.append(
            f"- {format_source_citation(source)}"
        )

    return "\n".join(
        lines
    )


# ---------------------------------------------------------------------------
# Claim verification
# ---------------------------------------------------------------------------

def claim_has_source(
    claim: str,
    source: SourceRecord,
) -> bool:
    """
    Determine whether a source plausibly supports a claim.

    This is intentionally a metadata-level check. It does not claim that
    the article is factually sufficient to prove the statement.
    """

    if not claim.strip():
        return False

    result = verify_source(
        source
    )

    return result.valid


@dataclass
class SourcedClaim:
    """
    A claim linked to one or more sources.
    """

    claim: str

    sources: list[SourceRecord]

    importance: str = "normal"

    claim_id: str = ""

    metadata: dict[str, Any] = field(
        default_factory=dict
    )

    def __post_init__(
        self,
    ) -> None:

        if not self.claim_id:

            self.claim_id = (
                create_claim_id(
                    self.claim
                )
            )


def verify_claim(
    claim: SourcedClaim,
) -> tuple[
    bool,
    list[str],
]:
    """
    Verify that a claim has at least one usable source.
    """

    errors: list[str] = []

    if not claim.claim.strip():

        errors.append(
            "Claim is empty."
        )

        return False, errors

    if not claim.sources:

        errors.append(
            "Claim has no associated sources."
        )

        return False, errors

    valid_sources = 0

    for source in claim.sources:

        result = verify_source(
            source
        )

        if result.valid:

            valid_sources += 1

    if valid_sources == 0:

        errors.append(
            "None of the associated sources "
            "passed verification."
        )

    return (
        len(errors) == 0,
        errors,
    )


# ---------------------------------------------------------------------------
# Research-item compatibility
# ---------------------------------------------------------------------------

def source_from_research_item(
    item: dict[str, Any],
) -> SourceRecord | None:
    """
    Convert a generic research item dictionary into a SourceRecord.

    This allows the source-verification system to work with the collectors
    without forcing every collector to import this module.
    """

    if not item:
        return None

    title = str(
        item.get(
            "title",
            "",
        )
    ).strip()

    url = str(
        item.get(
            "url",
            item.get(
                "link",
                "",
            ),
        )
    ).strip()

    if not title and not url:

        return None

    publisher = item.get(
        "publisher",
        item.get(
            "source",
            None,
        ),
    )

    published_at = item.get(
        "published_at",
        item.get(
            "published",
            None,
        ),
    )

    author = item.get(
        "author",
        None,
    )

    description = item.get(
        "description",
        item.get(
            "summary",
            None,
        ),
    )

    return create_source_record(
        title=title,
        url=url,
        publisher=publisher,
        published_at=published_at,
        author=author,
        description=description,
        metadata={
            key: value
            for key, value in item.items()
            if key not in {
                "title",
                "url",
                "link",
                "publisher",
                "source",
                "published_at",
                "published",
                "author",
                "description",
                "summary",
            }
        },
    )


def sources_from_research_items(
    items: list[dict[str, Any]],
) -> list[SourceRecord]:
    """
    Convert research items into source records.
    """

    sources: list[
        SourceRecord
    ] = []

    for item in items:

        source = (
            source_from_research_item(
                item
            )
        )

        if source is not None:

            sources.append(
                source
            )

    return remove_duplicate_sources(
        sources
    )


# ---------------------------------------------------------------------------
# Verification summary
# ---------------------------------------------------------------------------

def build_verification_summary(
    results: list[VerificationResult],
) -> dict[str, Any]:
    """
    Build a compact summary of source verification.
    """

    total = len(
        results
    )

    valid = sum(
        1
        for result in results
        if result.valid
    )

    invalid = (
        total - valid
    )

    warnings = sum(
        len(
            result.warnings
        )
        for result in results
    )

    return {
        "total_sources": total,
        "valid_sources": valid,
        "invalid_sources": invalid,
        "warnings": warnings,
        "verification_rate": (
            (valid / total) * 100
            if total
            else 0
        ),
    }


# ---------------------------------------------------------------------------
# Serialisation
# ---------------------------------------------------------------------------

def source_to_dict(
    source: SourceRecord,
) -> dict[str, Any]:
    """
    Convert a SourceRecord into a JSON-compatible dictionary.
    """

    return asdict(
        source
    )


def sources_to_dict(
    sources: list[SourceRecord],
) -> list[dict[str, Any]]:
    """
    Convert a collection of sources into dictionaries.
    """

    return [
        source_to_dict(
            source
        )
        for source in sources
    ]
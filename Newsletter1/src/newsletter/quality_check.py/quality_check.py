"""
Quality-control system for The Strategic Review.

This module performs a final automated check before an issue is sent.

It is deliberately conservative: a warning does not necessarily stop
delivery, but serious structural problems do.

The quality-control stage checks for:

- missing sections;
- suspiciously short content;
- missing sources;
- malformed Markdown;
- accidental prompt leakage;
- placeholder text;
- obvious AI/meta language;
- duplicate sections;
- incomplete headlines.

It does NOT attempt to fact-check the entire newsletter. Source
verification happens earlier in the pipeline.
"""

from __future__ import annotations

import logging
import re
from dataclasses import dataclass, field
from typing import Any

from src.newsletter.assembler import NewsletterIssue


logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

MIN_MAIN_CONTENT_WORDS = 800

MIN_DEEP_DIVE_WORDS = 1000

MAX_MAIN_CONTENT_WORDS = 12000

MAX_DEEP_DIVE_WORDS = 3500


# ---------------------------------------------------------------------------
# Result object
# ---------------------------------------------------------------------------

@dataclass
class QualityReport:
    """
    Results of the newsletter quality-control process.
    """

    passed: bool = True

    errors: list[str] = field(
        default_factory=list
    )

    warnings: list[str] = field(
        default_factory=list
    )

    checks_run: int = 0

    metadata: dict[str, Any] = field(
        default_factory=dict
    )

    def add_error(
        self,
        message: str,
    ) -> None:

        self.errors.append(
            message
        )

        self.passed = False

    def add_warning(
        self,
        message: str,
    ) -> None:

        self.warnings.append(
            message
        )

    def run_check(
        self,
    ) -> None:

        self.checks_run += 1


# ---------------------------------------------------------------------------
# Generic helpers
# ---------------------------------------------------------------------------

def count_words(
    text: str,
) -> int:
    """
    Approximate word count.
    """

    if not text:
        return 0

    return len(
        text.split()
    )


def contains_placeholder(
    text: str,
) -> bool:
    """
    Detect common unfinished-template placeholders.
    """

    if not text:
        return False

    patterns = [
        r"\[insert .*?\]",
        r"\[INSERT .*?\]",
        r"\{insert .*?\}",
        r"\{INSERT .*?\}",
        r"<insert .*?>",
        r"TODO",
        r"TBD",
        r"PLACEHOLDER",
        r"YOUR TEXT HERE",
        r"YOUR NAME HERE",
    ]

    lowered = text.lower()

    return any(
        re.search(
            pattern.lower(),
            lowered,
        )
        for pattern in patterns
    )


def contains_prompt_leak(
    text: str,
) -> bool:
    """
    Detect language suggesting that the AI accidentally exposed its
    instructions.
    """

    if not text:
        return False

    suspicious_phrases = [
        "as an ai",
        "as a language model",
        "according to your instructions",
        "according to the prompt",
        "the user asked me",
        "the system prompt",
        "my instructions were",
        "i was instructed to",
        "this prompt",
        "i cannot browse",
    ]

    lowered = text.lower()

    return any(
        phrase in lowered
        for phrase in suspicious_phrases
    )


def normalise_headings(
    text: str,
) -> list[str]:
    """
    Extract Markdown headings from content.
    """

    if not text:
        return []

    headings = re.findall(
        r"(?m)^#{1,6}\s+(.+?)\s*$",
        text,
    )

    return [
        heading.strip()
        for heading in headings
    ]


# ---------------------------------------------------------------------------
# Structural checks
# ---------------------------------------------------------------------------

def check_issue_structure(
    issue: NewsletterIssue,
    report: QualityReport,
) -> None:
    """
    Check that the issue contains the major editorial components.
    """

    report.run_check()

    if not issue.title.strip():

        report.add_error(
            "Newsletter has no title."
        )

    report.run_check()

    if not issue.issue_date.strip():

        report.add_error(
            "Newsletter has no issue date."
        )

    report.run_check()

    if not issue.main_content.strip():

        report.add_error(
            "Newsletter has no main content."
        )

    report.run_check()

    if not issue.strategic_outlook.strip():

        report.add_warning(
            "Strategic Outlook section is missing."
        )

    report.run_check()

    if not issue.things_to_watch.strip():

        report.add_warning(
            "Things to Watch section is missing."
        )

    report.run_check()

    if not issue.calendar.strip():

        report.add_warning(
            "International Calendar section is missing."
        )


# ---------------------------------------------------------------------------
# Length checks
# ---------------------------------------------------------------------------

def check_content_lengths(
    issue: NewsletterIssue,
    report: QualityReport,
) -> None:
    """
    Check whether major sections have plausible lengths.
    """

    report.run_check()

    main_words = count_words(
        issue.main_content
    )

    if main_words < MIN_MAIN_CONTENT_WORDS:

        report.add_warning(
            "Main newsletter content is unusually short "
            f"({main_words} words)."
        )

    if main_words > MAX_MAIN_CONTENT_WORDS:

        report.add_warning(
            "Main newsletter content is unusually long "
            f"({main_words} words)."
        )

    report.run_check()

    # The deep dive normally lives inside main_content after assembly.
    # If it is supplied separately in metadata, use that instead.
    deep_dive = issue.metadata.get(
        "deep_dive",
        "",
    )

    if deep_dive:

        deep_dive_words = count_words(
            deep_dive
        )

        if deep_dive_words < MIN_DEEP_DIVE_WORDS:

            report.add_warning(
                "Featured Deep Dive is unusually short "
                f"({deep_dive_words} words)."
            )

        if deep_dive_words > MAX_DEEP_DIVE_WORDS:

            report.add_warning(
                "Featured Deep Dive is unusually long "
                f"({deep_dive_words} words)."
            )


# ---------------------------------------------------------------------------
# Source checks
# ---------------------------------------------------------------------------

def check_sources(
    issue: NewsletterIssue,
    report: QualityReport,
) -> None:
    """
    Check that the issue has usable source information.
    """

    report.run_check()

    if not issue.sources:

        report.add_warning(
            "No sources were recorded for the issue."
        )

        return

    unique_sources = {
        str(source).strip().lower()
        for source in issue.sources
        if str(source).strip()
    }

    if len(unique_sources) == 0:

        report.add_warning(
            "Sources list exists but contains no usable sources."
        )

    if len(unique_sources) == 1:

        report.add_warning(
            "Only one unique source was recorded."
        )


# ---------------------------------------------------------------------------
# Placeholder checks
# ---------------------------------------------------------------------------

def check_placeholders(
    issue: NewsletterIssue,
    report: QualityReport,
) -> None:
    """
    Detect unfinished placeholders.
    """

    report.run_check()

    combined = "\n\n".join(
        [
            issue.main_content,
            issue.strategic_outlook,
            issue.things_to_watch,
            issue.calendar,
        ]
    )

    if contains_placeholder(
        combined
    ):

        report.add_error(
            "Newsletter contains unfinished placeholder text."
        )


# ---------------------------------------------------------------------------
# Prompt leakage checks
# ---------------------------------------------------------------------------

def check_prompt_leakage(
    issue: NewsletterIssue,
    report: QualityReport,
) -> None:
    """
    Detect obvious AI prompt leakage.
    """

    report.run_check()

    combined = "\n\n".join(
        [
            issue.main_content,
            issue.strategic_outlook,
            issue.things_to_watch,
            issue.calendar,
        ]
    )

    if contains_prompt_leak(
        combined
    ):

        report.add_error(
            "Newsletter appears to contain AI/prompt meta-language."
        )


# ---------------------------------------------------------------------------
# Heading checks
# ---------------------------------------------------------------------------

def check_headings(
    issue: NewsletterIssue,
    report: QualityReport,
) -> None:
    """
    Check for malformed or suspicious headings.
    """

    report.run_check()

    headings = normalise_headings(
        issue.main_content
    )

    if not headings:

        report.add_warning(
            "Main newsletter contains no Markdown headings."
        )

        return

    cleaned = [
        heading.lower()
        for heading in headings
    ]

    duplicates = {
        heading
        for heading in cleaned
        if cleaned.count(
            heading
        ) > 1
    }

    if duplicates:

        report.add_warning(
            "Duplicate section headings detected: "
            + ", ".join(
                sorted(
                    duplicates
                )
            )
        )


# ---------------------------------------------------------------------------
# Repetition checks
# ---------------------------------------------------------------------------

def check_repetition(
    issue: NewsletterIssue,
    report: QualityReport,
) -> None:
    """
    Look for unusually repeated sentences.

    This is intentionally simple. It catches obvious generation problems
    without attempting sophisticated linguistic analysis.
    """

    report.run_check()

    text = issue.main_content

    if not text:
        return

    sentences = re.split(
        r"(?<=[.!?])\s+",
        text,
    )

    normalised = []

    for sentence in sentences:

        sentence = sentence.strip()

        if len(sentence) < 40:
            continue

        sentence = re.sub(
            r"\s+",
            " ",
            sentence.lower(),
        )

        normalised.append(
            sentence
        )

    counts: dict[str, int] = {}

    for sentence in normalised:

        counts[sentence] = (
            counts.get(
                sentence,
                0,
            )
            + 1
        )

    repeated = [
        sentence
        for sentence, count in counts.items()
        if count >= 3
    ]

    if repeated:

        report.add_warning(
            "The newsletter contains sentences repeated "
            "three or more times."
        )


# ---------------------------------------------------------------------------
# Chart checks
# ---------------------------------------------------------------------------

def check_charts(
    issue: NewsletterIssue,
    report: QualityReport,
) -> None:
    """
    Validate chart metadata.
    """

    report.run_check()

    if not issue.charts:

        report.add_warning(
            "No charts are attached to this issue."
        )

        return

    for index, chart in enumerate(
        issue.charts,
        start=1,
    ):

        if not isinstance(
            chart,
            dict,
        ):

            report.add_error(
                f"Chart {index} has invalid metadata."
            )

            continue

        title = chart.get(
            "title"
        )

        if not title:

            report.add_warning(
                f"Chart {index} has no title."
            )


# ---------------------------------------------------------------------------
# Main-content checks
# ---------------------------------------------------------------------------

def check_main_content(
    issue: NewsletterIssue,
    report: QualityReport,
) -> None:
    """
    Perform general checks against the main content.
    """

    report.run_check()

    content = issue.main_content

    if not content.strip():

        report.add_error(
            "Main content is empty."
        )

        return

    if len(content.strip()) < 1000:

        report.add_warning(
            "Main content contains very little text."
        )


# ---------------------------------------------------------------------------
# Full quality-control pass
# ---------------------------------------------------------------------------

def run_quality_check(
    issue: NewsletterIssue,
) -> QualityReport:
    """
    Run every automated quality check.
    """

    report = QualityReport()

    logger.info(
        "Running final newsletter quality checks..."
    )

    check_issue_structure(
        issue,
        report,
    )

    check_content_lengths(
        issue,
        report,
    )

    check_sources(
        issue,
        report,
    )

    check_placeholders(
        issue,
        report,
    )

    check_prompt_leakage(
        issue,
        report,
    )

    check_headings(
        issue,
        report,
    )

    check_repetition(
        issue,
        report,
    )

    check_charts(
        issue,
        report,
    )

    check_main_content(
        issue,
        report,
    )

    logger.info(
        "Quality check complete: %s errors, %s warnings.",
        len(
            report.errors
        ),
        len(
            report.warnings
        ),
    )

    return report


# ---------------------------------------------------------------------------
# Delivery decision
# ---------------------------------------------------------------------------

def should_send_issue(
    report: QualityReport,
) -> bool:
    """
    Determine whether an issue is safe to send.

    Errors block delivery.

    Warnings do not automatically block delivery because some issues may
    legitimately have fewer charts or a shorter calendar.
    """

    return report.passed


# ---------------------------------------------------------------------------
# Human-readable report
# ---------------------------------------------------------------------------

def format_quality_report(
    report: QualityReport,
) -> str:
    """
    Convert a QualityReport into readable Markdown.
    """

    lines = [
        "# Newsletter Quality Report",
        "",
        f"**Status:** "
        f"{'PASS' if report.passed else 'FAIL'}",
        "",
        f"**Checks run:** {report.checks_run}",
        "",
    ]

    if report.errors:

        lines.append(
            "## Errors"
        )

        lines.append("")

        for error in report.errors:

            lines.append(
                f"- ❌ {error}"
            )

        lines.append("")

    if report.warnings:

        lines.append(
            "## Warnings"
        )

        lines.append("")

        for warning in report.warnings:

            lines.append(
                f"- ⚠️ {warning}"
            )

        lines.append("")

    if (
        not report.errors
        and not report.warnings
    ):

        lines.append(
            "No issues detected."
        )

    return "\n".join(
        lines
    )


# ---------------------------------------------------------------------------
# Convenience function
# ---------------------------------------------------------------------------

def validate_before_delivery(
    issue: NewsletterIssue,
) -> QualityReport:
    """
    Run the quality-control pass and raise an exception if a serious
    problem prevents delivery.
    """

    report = run_quality_check(
        issue
    )

    if not should_send_issue(
        report
    ):

        formatted = (
            format_quality_report(
                report
            )
        )

        logger.error(
            "Newsletter failed quality control.\n%s",
            formatted,
        )

        raise RuntimeError(
            "Newsletter failed final quality control."
        )

    return report
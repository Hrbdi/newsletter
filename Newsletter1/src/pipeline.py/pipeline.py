"""
Main orchestration pipeline for The Strategic Review.

The pipeline coordinates the major stages of the weekly newsletter:

1. Initialise configuration and logging.
2. Collect current news and research.
3. Clean and deduplicate the collected material.
4. Analyse and classify the week's developments.
5. Generate the featured deep dive.
6. Generate the "Things to Watch Next Week" section.
7. Collect and process calendar events.
8. Generate supporting data/charts where available.
9. Render the newsletter.
10. Send the newsletter by email.

The individual stages are intentionally delegated to specialised modules.
This file is responsible primarily for orchestration, error handling and
pipeline state.
"""

from __future__ import annotations

import argparse
import time
import traceback
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Callable

from src.utils.logging import (
    configure_logging,
    get_logger,
    log_pipeline_complete,
    log_pipeline_failure,
)


# ---------------------------------------------------------------------------
# Pipeline state
# ---------------------------------------------------------------------------

@dataclass
class PipelineState:
    """
    Stores the information produced during a newsletter run.

    Keeping the state in one object makes the pipeline easier to debug and
    allows later modules to consume the outputs of earlier stages without
    creating a large number of function arguments.
    """

    run_id: str

    started_at: datetime

    completed_at: datetime | None = None

    articles: list[dict[str, Any]] = field(
        default_factory=list
    )

    analysed_articles: list[dict[str, Any]] = field(
        default_factory=list
    )

    sections: dict[str, Any] = field(
        default_factory=dict
    )

    deep_dive: dict[str, Any] = field(
        default_factory=dict
    )

    watch_next_week: list[Any] = field(
        default_factory=list
    )

    calendar_events: list[Any] = field(
        default_factory=list
    )

    charts: list[Any] = field(
        default_factory=list
    )

    newsletter: Any = None

    email_result: Any = None

    metadata: dict[str, Any] = field(
        default_factory=dict
    )

    errors: list[str] = field(
        default_factory=list
    )

    warnings: list[str] = field(
        default_factory=list
    )


# ---------------------------------------------------------------------------
# Pipeline configuration
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class PipelineConfig:
    """
    Configuration for a newsletter generation run.

    Values can be overridden by the application's configuration layer.
    """

    newsletter_name: str = "The Strategic Review"

    dry_run: bool = False

    send_email: bool = True

    collect_news: bool = True

    generate_deep_dive: bool = True

    generate_watch_next_week: bool = True

    collect_calendar: bool = True

    generate_charts: bool = True

    render_newsletter: bool = True

    log_level: str = "INFO"


# ---------------------------------------------------------------------------
# Generic stage helpers
# ---------------------------------------------------------------------------

def _run_stage(
    stage_name: str,
    function: Callable[[], Any],
    logger,
) -> Any:
    """
    Execute one pipeline stage with consistent logging.

    Exceptions are allowed to propagate so the main pipeline can decide
    whether the failure should abort the run.
    """

    logger.info(
        "Starting stage: %s",
        stage_name,
    )

    started = time.perf_counter()

    try:

        result = function()

    except Exception:

        elapsed = (
            time.perf_counter()
            - started
        )

        logger.exception(
            (
                "Stage failed: %s "
                "(%.2fs)"
            ),
            stage_name,
            elapsed,
        )

        raise

    elapsed = (
        time.perf_counter()
        - started
    )

    logger.info(
        (
            "Completed stage: %s "
            "(%.2fs)"
        ),
        stage_name,
        elapsed,
    )

    return result


def _optional_stage(
    stage_name: str,
    function: Callable[[], Any],
    logger,
    state: PipelineState,
    default: Any = None,
) -> Any:
    """
    Execute a non-critical stage.

    Optional stages do not terminate the entire newsletter run if they fail.
    The error is recorded in PipelineState.
    """

    try:

        return _run_stage(
            stage_name,
            function,
            logger,
        )

    except Exception as error:

        message = (
            f"{stage_name} failed: "
            f"{error}"
        )

        state.warnings.append(
            message
        )

        logger.warning(
            message
        )

        logger.debug(
            traceback.format_exc()
        )

        return default


# ---------------------------------------------------------------------------
# Pipeline initialisation
# ---------------------------------------------------------------------------

def create_pipeline_state(
    run_id: str | None = None,
) -> PipelineState:
    """
    Create a new pipeline state object.
    """

    if not run_id:

        run_id = (
            datetime.now(
                timezone.utc
            ).strftime(
                "%Y%m%d-%H%M%S"
            )
            + "-"
            + uuid.uuid4().hex[:8]
        )

    return PipelineState(
        run_id=run_id,
        started_at=datetime.now(
            timezone.utc
        ),
    )


# ---------------------------------------------------------------------------
# Configuration loading
# ---------------------------------------------------------------------------

def load_application_config() -> Any:
    """
    Load the application's configuration.

    The import is intentionally performed inside the function so this
    pipeline remains importable even when configuration is being tested in
    isolation.
    """

    try:

        from src.config import (
            get_settings,
        )

        return get_settings()

    except ImportError:

        try:

            from src.config.settings import (
                get_settings,
            )

            return get_settings()

        except ImportError:

            return None


# ---------------------------------------------------------------------------
# Research stage
# ---------------------------------------------------------------------------

def collect_news(
    state: PipelineState,
    logger,
    config: Any = None,
) -> list[dict[str, Any]]:
    """
    Collect the week's news from the configured research sources.

    The actual source-specific work is delegated to the research layer.
    """

    # Preferred interface.
    try:

        from src.research import (
            collect_news as research_collect_news,
        )

        result = research_collect_news(
            config=config
        )

        if result is None:

            return []

        return list(
            result
        )

    except ImportError:

        logger.warning(
            (
                "src.research.collect_news "
                "is not currently available"
            )
        )

        return []


def clean_and_deduplicate_articles(
    articles: list[dict[str, Any]],
    logger,
) -> list[dict[str, Any]]:
    """
    Clean and deduplicate collected article records.
    """

    from src.utils.text import (
        clean_text,
        deduplicate_articles,
    )

    cleaned: list[
        dict[str, Any]
    ] = []

    for article in articles:

        if not isinstance(
            article,
            dict,
        ):
            continue

        item = dict(
            article
        )

        for key in (
            "title",
            "description",
            "summary",
            "content",
            "source",
            "url",
        ):

            if key in item:

                item[key] = clean_text(
                    item[key]
                )

        if not item.get(
            "title"
        ):

            continue

        cleaned.append(
            item
        )

    result = deduplicate_articles(
        cleaned
    )

    logger.info(
        (
            "Article processing: "
            "%d collected -> "
            "%d usable"
        ),
        len(articles),
        len(result),
    )

    return result


# ---------------------------------------------------------------------------
# Article analysis
# ---------------------------------------------------------------------------

def analyse_articles(
    articles: list[dict[str, Any]],
    logger,
    config: Any = None,
) -> list[dict[str, Any]]:
    """
    Analyse and classify the collected articles.

    The AI/research analysis module is responsible for deciding which
    developments matter and how they relate to the newsletter's editorial
    categories.
    """

    try:

        from src.ai import (
            analyse_articles as ai_analyse_articles,
        )

        result = ai_analyse_articles(
            articles,
            config=config,
        )

        if result is None:

            return articles

        return list(
            result
        )

    except ImportError:

        logger.warning(
            (
                "AI article analysis module "
                "is unavailable; using raw articles"
            )
        )

        return articles


# ---------------------------------------------------------------------------
# Section generation
# ---------------------------------------------------------------------------

def generate_sections(
    analysed_articles: list[dict[str, Any]],
    logger,
    config: Any = None,
) -> dict[str, Any]:
    """
    Generate the main regional/editorial newsletter sections.
    """

    try:

        from src.ai import (
            generate_sections as ai_generate_sections,
        )

        result = ai_generate_sections(
            analysed_articles,
            config=config,
        )

        if result is None:

            return {}

        return dict(
            result
        )

    except ImportError:

        logger.warning(
            (
                "Section-generation module "
                "is unavailable"
            )
        )

        return {}


# ---------------------------------------------------------------------------
# Deep dive
# ---------------------------------------------------------------------------

def generate_deep_dive(
    analysed_articles: list[dict[str, Any]],
    sections: dict[str, Any],
    logger,
    config: Any = None,
) -> dict[str, Any]:
    """
    Generate the week's featured deep dive.
    """

    try:

        from src.ai.deep_dive import (
            generate_deep_dive as ai_generate_deep_dive,
        )

        result = ai_generate_deep_dive(
            articles=analysed_articles,
            sections=sections,
            config=config,
        )

        if result is None:

            return {}

        if isinstance(
            result,
            dict,
        ):

            return result

        return {
            "content": result
        }

    except ImportError:

        logger.warning(
            (
                "Deep-dive module is unavailable"
            )
        )

        return {}


# ---------------------------------------------------------------------------
# Watch next week
# ---------------------------------------------------------------------------

def generate_watch_next_week(
    analysed_articles: list[dict[str, Any]],
    sections: dict[str, Any],
    logger,
    config: Any = None,
) -> list[Any]:
    """
    Generate the "Things to Watch Next Week" section.
    """

    try:

        from src.ai import (
            generate_watch_next_week as ai_generate_watch_next_week,
        )

        result = ai_generate_watch_next_week(
            articles=analysed_articles,
            sections=sections,
            config=config,
        )

        if result is None:

            return []

        return list(
            result
        )

    except ImportError:

        logger.warning(
            (
                "Watch-next-week module "
                "is unavailable"
            )
        )

        return []


# ---------------------------------------------------------------------------
# Calendar
# ---------------------------------------------------------------------------

def collect_calendar_events(
    logger,
    config: Any = None,
) -> list[Any]:
    """
    Collect relevant upcoming calendar events.

    This is deliberately delegated to the calendar package because that
    package may combine international events with location-specific events.
    """

    try:

        from src.calendar import (
            get_upcoming_events,
        )

        result = get_upcoming_events(
            config=config
        )

        if result is None:

            return []

        return list(
            result
        )

    except ImportError:

        logger.warning(
            (
                "Calendar module is unavailable"
            )
        )

        return []


# ---------------------------------------------------------------------------
# Charts
# ---------------------------------------------------------------------------

def generate_charts(
    state: PipelineState,
    logger,
    config: Any = None,
) -> list[Any]:
    """
    Generate charts/data visualisations for the newsletter.
    """

    try:

        from src.charts import (
            generate_newsletter_charts,
        )

        result = generate_newsletter_charts(
            articles=state.analysed_articles,
            sections=state.sections,
            config=config,
        )

        if result is None:

            return []

        return list(
            result
        )

    except ImportError:

        logger.warning(
            (
                "Chart-generation module "
                "is unavailable"
            )
        )

        return []


# ---------------------------------------------------------------------------
# Newsletter rendering
# ---------------------------------------------------------------------------

def render_newsletter(
    state: PipelineState,
    logger,
    config: Any = None,
) -> Any:
    """
    Render the final newsletter.
    """

    try:

        from src.newsletter import (
            render_newsletter as newsletter_render,
        )

        return newsletter_render(
            state=state,
            config=config,
        )

    except ImportError:

        logger.warning(
            (
                "Newsletter renderer is unavailable"
            )
        )

        # A fallback structure is useful during development and testing.
        return {
            "subject": (
                "The Strategic Review"
            ),
            "sections": state.sections,
            "deep_dive": state.deep_dive,
            "watch_next_week": (
                state.watch_next_week
            ),
            "calendar": (
                state.calendar_events
            ),
            "charts": state.charts,
        }


# ---------------------------------------------------------------------------
# Email delivery
# ---------------------------------------------------------------------------

def send_newsletter(
    newsletter: Any,
    logger,
    config: Any = None,
) -> Any:
    """
    Send the completed newsletter through the configured email provider.
    """

    try:

        from src.email import (
            send_newsletter as email_send_newsletter,
        )

        return email_send_newsletter(
            newsletter,
            config=config,
        )

    except ImportError:

        logger.warning(
            (
                "Email delivery module is unavailable"
            )
        )

        return None


# ---------------------------------------------------------------------------
# Main pipeline
# ---------------------------------------------------------------------------

def run_pipeline(
    pipeline_config: PipelineConfig | None = None,
    application_config: Any = None,
    run_id: str | None = None,
) -> PipelineState:
    """
    Execute a complete Strategic Review newsletter run.

    Parameters
    ----------
    pipeline_config:
        Controls which stages are enabled.

    application_config:
        Application/API configuration.

    run_id:
        Optional identifier useful for debugging and GitHub Actions logs.

    Returns
    -------
    PipelineState
        State produced by the run.
    """

    if pipeline_config is None:

        pipeline_config = (
            PipelineConfig()
        )

    logger = configure_logging(
        level=pipeline_config.log_level
    )

    state = create_pipeline_state(
        run_id
    )

    logger.info(
        "=" * 72
    )

    logger.info(
        "THE STRATEGIC REVIEW"
    )

    logger.info(
        "Weekly newsletter pipeline"
    )

    logger.info(
        "Run ID: %s",
        state.run_id,
    )

    logger.info(
        "=" * 72
    )

    started = time.perf_counter()

    try:

        # ---------------------------------------------------------------
        # Configuration
        # ---------------------------------------------------------------

        if application_config is None:

            application_config = (
                load_application_config()
            )

        state.metadata[
            "newsletter_name"
        ] = pipeline_config.newsletter_name

        state.metadata[
            "dry_run"
        ] = pipeline_config.dry_run

        # ---------------------------------------------------------------
        # News collection
        # ---------------------------------------------------------------

        if pipeline_config.collect_news:

            state.articles = _run_stage(
                "news collection",
                lambda: collect_news(
                    state,
                    logger,
                    application_config,
                ),
                logger,
            )

            state.articles = _run_stage(
                "article cleaning and deduplication",
                lambda: clean_and_deduplicate_articles(
                    state.articles,
                    logger,
                ),
                logger,
            )

        # ---------------------------------------------------------------
        # AI analysis
        # ---------------------------------------------------------------

        state.analysed_articles = _run_stage(
            "article analysis",
            lambda: analyse_articles(
                state.articles,
                logger,
                application_config,
            ),
            logger,
        )

        # ---------------------------------------------------------------
        # Main newsletter sections
        # ---------------------------------------------------------------

        state.sections = _run_stage(
            "newsletter section generation",
            lambda: generate_sections(
                state.analysed_articles,
                logger,
                application_config,
            ),
            logger,
        )

        # ---------------------------------------------------------------
        # Featured deep dive
        # ---------------------------------------------------------------

        if pipeline_config.generate_deep_dive:

            state.deep_dive = _run_stage(
                "featured deep dive",
                lambda: generate_deep_dive(
                    state.analysed_articles,
                    state.sections,
                    logger,
                    application_config,
                ),
                logger,
            )

        # ---------------------------------------------------------------
        # Things to watch next week
        # ---------------------------------------------------------------

        if pipeline_config.generate_watch_next_week:

            state.watch_next_week = _run_stage(
                "things to watch next week",
                lambda: generate_watch_next_week(
                    state.analysed_articles,
                    state.sections,
                    logger,
                    application_config,
                ),
                logger,
            )

        # ---------------------------------------------------------------
        # Calendar
        # ---------------------------------------------------------------

        if pipeline_config.collect_calendar:

            state.calendar_events = (
                _optional_stage(
                    "calendar collection",
                    lambda: collect_calendar_events(
                        logger,
                        application_config,
                    ),
                    logger,
                    state,
                    default=[],
                )
            )

        # ---------------------------------------------------------------
        # Charts
        # ---------------------------------------------------------------

        if pipeline_config.generate_charts:

            state.charts = _optional_stage(
                "chart generation",
                lambda: generate_charts(
                    state,
                    logger,
                    application_config,
                ),
                logger,
                state,
                default=[],
            )

        # ---------------------------------------------------------------
        # Newsletter rendering
        # ---------------------------------------------------------------

        if pipeline_config.render_newsletter:

            state.newsletter = _run_stage(
                "newsletter rendering",
                lambda: render_newsletter(
                    state,
                    logger,
                    application_config,
                ),
                logger,
            )

        # ---------------------------------------------------------------
        # Email delivery
        # ---------------------------------------------------------------

        if (
            pipeline_config.send_email
            and not pipeline_config.dry_run
        ):

            state.email_result = _run_stage(
                "email delivery",
                lambda: send_newsletter(
                    state.newsletter,
                    logger,
                    application_config,
                ),
                logger,
            )

        elif pipeline_config.dry_run:

            logger.info(
                (
                    "Dry-run enabled; "
                    "email delivery skipped"
                )
            )

        else:

            logger.info(
                (
                    "Email delivery disabled "
                    "by configuration"
                )
            )

        # ---------------------------------------------------------------
        # Complete
        # ---------------------------------------------------------------

        state.completed_at = (
            datetime.now(
                timezone.utc
            )
        )

        elapsed = (
            time.perf_counter()
            - started
        )

        state.metadata[
            "duration_seconds"
        ] = elapsed

        log_pipeline_complete(
            logger,
            elapsed,
        )

        logger.info(
            "Articles collected: %d",
            len(
                state.articles
            ),
        )

        logger.info(
            "Articles analysed: %d",
            len(
                state.analysed_articles
            ),
        )

        logger.info(
            "Calendar events: %d",
            len(
                state.calendar_events
            ),
        )

        logger.info(
            "Charts generated: %d",
            len(
                state.charts
            ),
        )

        logger.info(
            "Warnings: %d",
            len(
                state.warnings
            ),
        )

        logger.info(
            "=" * 72
        )

        return state

    except Exception as error:

        state.errors.append(
            str(error)
        )

        logger.exception(
            (
                "Strategic Review pipeline "
                "failed: %s"
            ),
            error,
        )

        logger.debug(
            traceback.format_exc()
        )

        raise


# ---------------------------------------------------------------------------
# Convenience functions
# ---------------------------------------------------------------------------

def run_dry_run(
    run_id: str | None = None,
) -> PipelineState:
    """
    Run the complete pipeline without sending an email.

    Useful for local testing.
    """

    config = PipelineConfig(
        dry_run=True,
        send_email=False,
    )

    return run_pipeline(
        pipeline_config=config,
        run_id=run_id,
    )


def run_newsletter(
    run_id: str | None = None,
) -> PipelineState:
    """
    Convenience wrapper for the normal weekly run.
    """

    return run_pipeline(
        pipeline_config=PipelineConfig(),
        run_id=run_id,
    )


# ---------------------------------------------------------------------------
# Command-line interface
# ---------------------------------------------------------------------------

def build_argument_parser() -> argparse.ArgumentParser:
    """
    Create the command-line argument parser.
    """

    parser = argparse.ArgumentParser(
        description=(
            "Generate and optionally send "
            "The Strategic Review."
        )
    )

    parser.add_argument(
        "--dry-run",
        action="store_true",
        help=(
            "Generate the newsletter without "
            "sending the email."
        ),
    )

    parser.add_argument(
        "--no-email",
        action="store_true",
        help=(
            "Disable email delivery."
        ),
    )

    parser.add_argument(
        "--no-calendar",
        action="store_true",
        help=(
            "Skip calendar collection."
        ),
    )

    parser.add_argument(
        "--no-charts",
        action="store_true",
        help=(
            "Skip chart generation."
        ),
    )

    parser.add_argument(
        "--no-deep-dive",
        action="store_true",
        help=(
            "Skip the featured deep dive."
        ),
    )

    parser.add_argument(
        "--log-level",
        default="INFO",
        choices=(
            "DEBUG",
            "INFO",
            "WARNING",
            "ERROR",
            "CRITICAL",
        ),
        help=(
            "Logging verbosity."
        ),
    )

    parser.add_argument(
        "--run-id",
        default=None,
        help=(
            "Optional identifier for the run."
        ),
    )

    return parser


def main() -> int:
    """
    Command-line entry point.
    """

    parser = build_argument_parser()

    args = parser.parse_args()

    config = PipelineConfig(
        dry_run=args.dry_run,
        send_email=not args.no_email,
        collect_calendar=not args.no_calendar,
        generate_charts=not args.no_charts,
        generate_deep_dive=not args.no_deep_dive,
        log_level=args.log_level,
    )

    try:

        run_pipeline(
            pipeline_config=config,
            run_id=args.run_id,
        )

        return 0

    except KeyboardInterrupt:

        print(
            "\nPipeline interrupted.",
            flush=True,
        )

        return 130

    except Exception:

        return 1


if __name__ == "__main__":

    raise SystemExit(
        main()
    )
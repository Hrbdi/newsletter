"""
Chart generation system for The Strategic Review.

This module takes chart specifications and quantitative data and produces
PNG charts that can later be embedded into the newsletter email.

The chart decision process happens separately in decision.py.
"""

from __future__ import annotations

import logging
import re
from pathlib import Path
from typing import Any

import matplotlib

# GitHub Actions has no graphical display, so matplotlib must use a
# non-interactive backend.
matplotlib.use("Agg")

import matplotlib.pyplot as plt


logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------

ROOT_DIR = Path(__file__).resolve().parents[2]

CHART_DIRECTORY = (
    ROOT_DIR
    / "data"
    / "charts"
)


# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

MAX_CHARTS = 3

FIGURE_WIDTH = 10

FIGURE_HEIGHT = 5.5

DPI = 160


# ---------------------------------------------------------------------------
# Utility functions
# ---------------------------------------------------------------------------

def ensure_chart_directory() -> Path:
    """
    Create the chart directory if it does not already exist.
    """

    CHART_DIRECTORY.mkdir(
        parents=True,
        exist_ok=True,
    )

    return CHART_DIRECTORY


def slugify(
    text: str,
) -> str:
    """
    Convert a title into a safe filename.
    """

    text = text.lower()

    text = re.sub(
        r"[^a-z0-9]+",
        "_",
        text,
    )

    text = text.strip("_")

    return text[:80] or "chart"


def safe_float(
    value: Any,
) -> float | None:
    """
    Convert a value to float where possible.
    """

    if value is None:
        return None

    try:

        if isinstance(
            value,
            str,
        ):
            value = value.replace(
                ",",
                "",
            )

            value = value.replace(
                "%",
                "",
            )

        return float(
            value
        )

    except (
        TypeError,
        ValueError,
    ):

        return None


# ---------------------------------------------------------------------------
# Data preparation
# ---------------------------------------------------------------------------

def extract_quantitative_data(
    development: dict[str, Any],
) -> list[dict[str, Any]]:
    """
    Extract quantitative data from a research development.
    """

    data = development.get(
        "quantitative_data",
        [],
    )

    if not isinstance(
        data,
        list,
    ):
        return []

    return data


def prepare_series(
    quantitative_data: list[dict[str, Any]],
) -> tuple[list[str], list[float]]:
    """
    Convert research data into labels and numeric values.
    """

    labels = []

    values = []

    for item in quantitative_data:

        if not isinstance(
            item,
            dict,
        ):
            continue

        value = safe_float(
            item.get(
                "value"
            )
        )

        if value is None:
            continue

        date = item.get(
            "date"
        )

        metric = item.get(
            "metric",
            "",
        )

        label = (
            str(date)
            if date
            else str(metric)
        )

        labels.append(
            label
        )

        values.append(
            value
        )

    return (
        labels,
        values,
    )


# ---------------------------------------------------------------------------
# Chart types
# ---------------------------------------------------------------------------

def create_line_chart(
    title: str,
    labels: list[str],
    values: list[float],
    output_path: Path,
) -> None:
    """
    Create a line chart.
    """

    fig, ax = plt.subplots(
        figsize=(
            FIGURE_WIDTH,
            FIGURE_HEIGHT,
        )
    )

    ax.plot(
        labels,
        values,
        marker="o",
    )

    ax.set_title(
        title,
        fontsize=15,
        pad=15,
    )

    ax.set_xlabel(
        "Date"
    )

    ax.set_ylabel(
        "Value"
    )

    ax.grid(
        axis="y",
        alpha=0.25,
    )

    fig.autofmt_xdate()

    fig.tight_layout()

    fig.savefig(
        output_path,
        dpi=DPI,
        bbox_inches="tight",
    )

    plt.close(
        fig
    )


def create_bar_chart(
    title: str,
    labels: list[str],
    values: list[float],
    output_path: Path,
) -> None:
    """
    Create a bar chart.
    """

    fig, ax = plt.subplots(
        figsize=(
            FIGURE_WIDTH,
            FIGURE_HEIGHT,
        )
    )

    ax.bar(
        labels,
        values,
    )

    ax.set_title(
        title,
        fontsize=15,
        pad=15,
    )

    ax.set_ylabel(
        "Value"
    )

    ax.grid(
        axis="y",
        alpha=0.25,
    )

    fig.autofmt_xdate()

    fig.tight_layout()

    fig.savefig(
        output_path,
        dpi=DPI,
        bbox_inches="tight",
    )

    plt.close(
        fig
    )


def create_area_chart(
    title: str,
    labels: list[str],
    values: list[float],
    output_path: Path,
) -> None:
    """
    Create an area chart.
    """

    fig, ax = plt.subplots(
        figsize=(
            FIGURE_WIDTH,
            FIGURE_HEIGHT,
        )
    )

    ax.fill_between(
        range(len(values)),
        values,
        alpha=0.25,
    )

    ax.plot(
        range(len(values)),
        values,
    )

    ax.set_xticks(
        range(len(labels))
    )

    ax.set_xticklabels(
        labels,
        rotation=30,
        ha="right",
    )

    ax.set_title(
        title,
        fontsize=15,
        pad=15,
    )

    ax.set_ylabel(
        "Value"
    )

    ax.grid(
        axis="y",
        alpha=0.25,
    )

    fig.tight_layout()

    fig.savefig(
        output_path,
        dpi=DPI,
        bbox_inches="tight",
    )

    plt.close(
        fig
    )


def create_scatter_chart(
    title: str,
    labels: list[str],
    values: list[float],
    output_path: Path,
) -> None:
    """
    Create a simple scatter chart.

    Labels are retained as x-axis annotations.
    """

    fig, ax = plt.subplots(
        figsize=(
            FIGURE_WIDTH,
            FIGURE_HEIGHT,
        )
    )

    x_values = list(
        range(len(values))
    )

    ax.scatter(
        x_values,
        values,
    )

    ax.set_xticks(
        x_values
    )

    ax.set_xticklabels(
        labels,
        rotation=30,
        ha="right",
    )

    ax.set_title(
        title,
        fontsize=15,
        pad=15,
    )

    ax.set_ylabel(
        "Value"
    )

    ax.grid(
        axis="y",
        alpha=0.25,
    )

    fig.tight_layout()

    fig.savefig(
        output_path,
        dpi=DPI,
        bbox_inches="tight",
    )

    plt.close(
        fig
    )


# ---------------------------------------------------------------------------
# Individual chart generation
# ---------------------------------------------------------------------------

def generate_chart(
    chart: dict[str, Any],
    quantitative_data: list[dict[str, Any]],
    index: int,
) -> Path | None:
    """
    Generate one chart from a chart specification and data.
    """

    if not quantitative_data:
        logger.warning(
            "No quantitative data available for chart '%s'.",
            chart.get(
                "title",
                "Unknown",
            ),
        )

        return None

    labels, values = prepare_series(
        quantitative_data
    )

    if len(values) < 2:
        logger.warning(
            "Not enough data points for chart '%s'.",
            chart.get(
                "title",
                "Unknown",
            ),
        )

        return None

    title = str(
        chart.get(
            "title",
            "Strategic Review Chart",
        )
    )

    chart_type = str(
        chart.get(
            "type",
            "line",
        )
    ).lower()

    directory = ensure_chart_directory()

    filename = (
        f"chart_{index}_"
        f"{slugify(title)}.png"
    )

    output_path = (
        directory
        / filename
    )

    try:

        if chart_type == "line":

            create_line_chart(
                title,
                labels,
                values,
                output_path,
            )

        elif chart_type in {
            "bar",
            "grouped_bar",
        }:

            create_bar_chart(
                title,
                labels,
                values,
                output_path,
            )

        elif chart_type == "area":

            create_area_chart(
                title,
                labels,
                values,
                output_path,
            )

        elif chart_type == "scatter":

            create_scatter_chart(
                title,
                labels,
                values,
                output_path,
            )

        else:

            logger.warning(
                "Unsupported chart type '%s'.",
                chart_type,
            )

            return None

    except Exception:

        logger.exception(
            "Failed to generate chart '%s'.",
            title,
        )

        return None

    logger.info(
        "Generated chart: %s",
        output_path,
    )

    return output_path


# ---------------------------------------------------------------------------
# Public function
# ---------------------------------------------------------------------------

def generate_charts(
    chart_plan: list[dict[str, Any]],
    research_developments: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """
    Generate charts from the chart plan.

    Returns an updated chart plan containing filenames for successfully
    generated charts.

    The function intentionally fails gracefully. A chart problem should
    never stop the weekly newsletter from being sent.
    """

    if not chart_plan:
        logger.info(
            "No charts requested."
        )

        return []

    if not research_developments:
        logger.info(
            "No research developments available for charts."
        )

        return []

    generated = []

    for index, chart in enumerate(
        chart_plan[:MAX_CHARTS],
        start=1,
    ):

        data_needed = str(
            chart.get(
                "data_needed",
                "",
            )
        ).lower()

        matching_data = []

        for development in research_developments:

            quantitative = (
                extract_quantitative_data(
                    development
                )
            )

            for item in quantitative:

                metric = str(
                    item.get(
                        "metric",
                        "",
                    )
                ).lower()

                if (
                    metric
                    and metric in data_needed
                ):
                    matching_data.append(
                        item
                    )

        # If the precise metric could not be matched, use all available
        # quantitative data as a fallback.
        if not matching_data:

            for development in research_developments:

                matching_data.extend(
                    extract_quantitative_data(
                        development
                    )
                )

        output_path = generate_chart(
            chart=chart,
            quantitative_data=matching_data,
            index=index,
        )

        if output_path is None:
            continue

        updated_chart = dict(
            chart
        )

        updated_chart[
            "filename"
        ] = output_path.name

        generated.append(
            updated_chart
        )

    logger.info(
        "Successfully generated %d chart(s).",
        len(generated),
    )

    return generated
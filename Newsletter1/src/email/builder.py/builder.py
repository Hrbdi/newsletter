"""
HTML email builder for The Strategic Review.

Responsibilities:

- Convert Markdown newsletter content into HTML.
- Apply the newsletter's visual design.
- Insert optional charts.
- Add issue metadata.
- Produce email-client-friendly HTML.

The resulting HTML is designed primarily for Gmail and other modern
email clients.
"""

from __future__ import annotations

import base64
import logging
import mimetypes
from datetime import datetime
from pathlib import Path
from typing import Any

import markdown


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
# Newsletter styling
# ---------------------------------------------------------------------------

EMAIL_CSS = """
body {
    margin: 0;
    padding: 0;
    background: #f4f4f1;
    color: #222222;
    font-family:
        -apple-system,
        BlinkMacSystemFont,
        "Segoe UI",
        Helvetica,
        Arial,
        sans-serif;
    line-height: 1.65;
}

.wrapper {
    width: 100%;
    padding: 32px 0;
}

.container {
    max-width: 760px;
    margin: 0 auto;
    background: #ffffff;
}

.header {
    padding: 42px 48px 32px 48px;
    border-bottom: 1px solid #dddddd;
}

.publication {
    font-size: 13px;
    letter-spacing: 2px;
    text-transform: uppercase;
    color: #666666;
    font-weight: 600;
}

.title {
    margin: 12px 0 8px 0;
    font-family: Georgia, "Times New Roman", serif;
    font-size: 42px;
    line-height: 1.1;
    font-weight: 700;
}

.subtitle {
    color: #666666;
    font-size: 15px;
}

.content {
    padding: 40px 48px 48px 48px;
}

.content h1 {
    font-family: Georgia, "Times New Roman", serif;
    font-size: 30px;
    line-height: 1.25;
    margin-top: 42px;
    margin-bottom: 18px;
    border-bottom: 1px solid #dddddd;
    padding-bottom: 8px;
}

.content h2 {
    font-family: Georgia, "Times New Roman", serif;
    font-size: 23px;
    line-height: 1.3;
    margin-top: 34px;
    margin-bottom: 12px;
}

.content h3 {
    font-family: Georgia, "Times New Roman", serif;
    font-size: 19px;
    margin-top: 28px;
    margin-bottom: 10px;
}

.content p {
    margin: 0 0 18px 0;
}

.content ul,
.content ol {
    margin-bottom: 20px;
    padding-left: 25px;
}

.content li {
    margin-bottom: 7px;
}

.content a {
    color: #174a7e;
    text-decoration: underline;
}

.content blockquote {
    margin: 24px 0;
    padding: 14px 20px;
    border-left: 4px solid #999999;
    background: #f7f7f7;
    color: #444444;
}

.content code {
    background: #f1f1f1;
    padding: 2px 5px;
    font-family: monospace;
}

.content table {
    width: 100%;
    border-collapse: collapse;
    margin: 24px 0;
    font-size: 14px;
}

.content th,
.content td {
    border: 1px solid #dddddd;
    padding: 9px;
    text-align: left;
}

.content th {
    background: #f1f1f1;
    font-weight: 600;
}

.chart {
    margin: 32px 0;
    text-align: center;
}

.chart img {
    max-width: 100%;
    height: auto;
}

.chart-caption {
    margin-top: 8px;
    font-size: 12px;
    color: #666666;
    text-align: left;
}

.footer {
    padding: 28px 48px 40px 48px;
    border-top: 1px solid #dddddd;
    color: #777777;
    font-size: 12px;
    line-height: 1.5;
}

@media only screen and (max-width: 600px) {

    .wrapper {
        padding: 0;
    }

    .container {
        width: 100%;
    }

    .header {
        padding: 30px 24px 24px 24px;
    }

    .title {
        font-size: 34px;
    }

    .content {
        padding: 28px 24px 36px 24px;
    }

    .footer {
        padding: 24px;
    }
}
"""


# ---------------------------------------------------------------------------
# Markdown conversion
# ---------------------------------------------------------------------------

def markdown_to_html(
    content: str,
) -> str:
    """
    Convert newsletter Markdown into HTML.

    Extensions provide tables, fenced code blocks and common Markdown
    conveniences.
    """

    return markdown.markdown(
        content,
        extensions=[
            "extra",
            "tables",
            "sane_lists",
        ],
    )


# ---------------------------------------------------------------------------
# Chart handling
# ---------------------------------------------------------------------------

def find_chart_file(
    chart: dict[str, Any],
    index: int,
) -> Path | None:
    """
    Attempt to locate a generated chart.

    Charts are expected to be written into data/charts/.

    We support both:

    chart_1.png
    chart_2.png
    ...

    and an explicitly supplied filename.
    """

    filename = chart.get(
        "filename"
    )

    if filename:

        candidate = (
            CHART_DIRECTORY
            / str(filename)
        )

        if candidate.exists():
            return candidate

    default_candidate = (
        CHART_DIRECTORY
        / f"chart_{index}.png"
    )

    if default_candidate.exists():
        return default_candidate

    return None


def image_to_data_uri(
    image_path: Path,
) -> str | None:
    """
    Convert a local image to a base64 data URI.

    This allows charts to be embedded directly into the HTML email.
    """

    try:

        data = image_path.read_bytes()

    except OSError:

        logger.exception(
            "Unable to read chart: %s",
            image_path,
        )

        return None

    mime_type, _ = mimetypes.guess_type(
        image_path.name
    )

    if not mime_type:
        mime_type = "image/png"

    encoded = base64.b64encode(
        data
    ).decode("ascii")

    return (
        f"data:{mime_type};base64,"
        f"{encoded}"
    )


def build_chart_html(
    chart_plan: list[dict[str, Any]],
) -> str:
    """
    Build HTML for available generated charts.

    If a chart was recommended but has not actually been generated,
    it is silently omitted.
    """

    if not chart_plan:
        return ""

    blocks = []

    for index, chart in enumerate(
        chart_plan,
        start=1,
    ):

        chart_file = find_chart_file(
            chart,
            index,
        )

        if not chart_file:
            logger.info(
                "No generated image found for chart %d.",
                index,
            )
            continue

        data_uri = image_to_data_uri(
            chart_file
        )

        if not data_uri:
            continue

        title = str(
            chart.get(
                "title",
                "Chart",
            )
        )

        reason = str(
            chart.get(
                "reason",
                "",
            )
        )

        blocks.append(
            f"""
            <div class="chart">
                <img
                    src="{data_uri}"
                    alt="{title}"
                />
                <div class="chart-caption">
                    <strong>{title}</strong>
                    {" — " + reason if reason else ""}
                </div>
            </div>
            """
        )

    return "\n".join(
        blocks
    )


# ---------------------------------------------------------------------------
# Header/footer
# ---------------------------------------------------------------------------

def build_header() -> str:
    """
    Build the newsletter header.
    """

    current_date = datetime.now().strftime(
        "%d %B %Y"
    )

    return f"""
    <div class="header">

        <div class="publication">
            Weekly Intelligence Briefing
        </div>

        <div class="title">
            The Strategic Review
        </div>

        <div class="subtitle">
            Geopolitics · Economics · Diplomacy · Security
            <br>
            {current_date}
        </div>

    </div>
    """


def build_footer() -> str:
    """
    Build the newsletter footer.
    """

    return """
    <div class="footer">

        <strong>The Strategic Review</strong><br><br>

        A weekly briefing on geopolitics, economics, diplomacy
        and international security.

        <br><br>

        This briefing is generated from publicly available reporting
        and analytical sources. Interpretations and forward-looking
        assessments represent editorial analysis rather than certainty.

    </div>
    """


# ---------------------------------------------------------------------------
# Public builder
# ---------------------------------------------------------------------------

def build_email(
    content: str,
    chart_plan: list[dict[str, Any]] | None = None,
) -> str:
    """
    Build the complete HTML newsletter.

    Args:
        content:
            Markdown newsletter content.

        chart_plan:
            Optional list of chart specifications.

    Returns:
        Complete HTML document suitable for email delivery.
    """

    if not content or not content.strip():
        raise ValueError(
            "Cannot build an email from empty content."
        )

    chart_plan = chart_plan or []

    body_html = markdown_to_html(
        content
    )

    charts_html = build_chart_html(
        chart_plan
    )

    if charts_html:

        body_html += (
            "\n"
            + charts_html
        )

    header = build_header()

    footer = build_footer()

    html = f"""
<!DOCTYPE html>

<html lang="en">

<head>

    <meta charset="UTF-8">

    <meta
        name="viewport"
        content="width=device-width, initial-scale=1.0"
    >

    <title>
        The Strategic Review
    </title>

    <style>
        {EMAIL_CSS}
    </style>

</head>

<body>

    <div class="wrapper">

        <div class="container">

            {header}

            <div class="content">
                {body_html}
            </div>

            {footer}

        </div>

    </div>

</body>

</html>
"""

    return html.strip()
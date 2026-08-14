"""
Market and economic data collection for The Strategic Review.

This module provides a common interface for retrieving quantitative data
used by the newsletter's charts and analysis.

The system is designed around a provider-independent format so that
different data sources can be added without changing the rest of the
newsletter pipeline.

Examples of useful indicators include:

- GDP growth
- inflation
- unemployment
- interest rates
- government bond yields
- exchange rates
- commodity prices
- stock-market indices

The module currently uses public APIs where practical and gracefully
handles unavailable data.
"""

from __future__ import annotations

import logging
import os
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from typing import Any

import requests


logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

DEFAULT_TIMEOUT = 20

DEFAULT_LOOKBACK_DAYS = 365

MAX_DATA_POINTS = 500


# ---------------------------------------------------------------------------
# Data structures
# ---------------------------------------------------------------------------

@dataclass
class DataPoint:
    """
    Represents one quantitative observation.
    """

    date: str

    value: float

    label: str = ""

    source: str = ""

    metadata: dict[str, Any] = field(
        default_factory=dict
    )


@dataclass
class EconomicSeries:
    """
    Represents a time series of economic or market observations.
    """

    name: str

    identifier: str

    unit: str

    source: str

    points: list[DataPoint] = field(
        default_factory=list
    )

    metadata: dict[str, Any] = field(
        default_factory=dict
    )


# ---------------------------------------------------------------------------
# HTTP helpers
# ---------------------------------------------------------------------------

def get_timeout() -> int:
    """
    Return the configured HTTP timeout.
    """

    try:

        return int(
            os.getenv(
                "MARKET_DATA_TIMEOUT",
                DEFAULT_TIMEOUT,
            )
        )

    except ValueError:

        return DEFAULT_TIMEOUT


def make_request(
    url: str,
    params: dict[str, Any] | None = None,
) -> requests.Response | None:
    """
    Make a GET request with basic error handling.
    """

    try:

        response = requests.get(
            url,
            params=params,
            timeout=get_timeout(),
            headers={
                "User-Agent": (
                    "The-Strategic-Review/1.0"
                )
            },
        )

        response.raise_for_status()

        return response

    except requests.RequestException:

        logger.exception(
            "Market-data request failed: %s",
            url,
        )

        return None


# ---------------------------------------------------------------------------
# Generic validation
# ---------------------------------------------------------------------------

def parse_numeric(
    value: Any,
) -> float | None:
    """
    Safely convert a value into a float.
    """

    if value is None:
        return None

    if isinstance(
        value,
        bool,
    ):
        return None

    try:

        return float(
            value
        )

    except (
        TypeError,
        ValueError,
    ):

        return None


def normalise_date(
    value: Any,
) -> str | None:
    """
    Convert a supported date representation into ISO format.
    """

    if isinstance(
        value,
        datetime,
    ):

        return value.date().isoformat()

    if isinstance(
        value,
        date,
    ):

        return value.isoformat()

    if not isinstance(
        value,
        str,
    ):

        return None

    value = value.strip()

    if not value:
        return None

    # Try ISO first.
    try:

        return date.fromisoformat(
            value[:10]
        ).isoformat()

    except ValueError:

        pass

    # Common alternative format.
    for fmt in (
        "%d/%m/%Y",
        "%m/%d/%Y",
        "%d-%m-%Y",
        "%Y/%m/%d",
    ):

        try:

            return datetime.strptime(
                value,
                fmt,
            ).date().isoformat()

        except ValueError:

            continue

    return None


# ---------------------------------------------------------------------------
# Series cleaning
# ---------------------------------------------------------------------------

def clean_series(
    series: EconomicSeries,
) -> EconomicSeries:
    """
    Validate, sort and deduplicate a time series.
    """

    cleaned: dict[str, DataPoint] = {}

    for point in series.points:

        point_date = normalise_date(
            point.date
        )

        value = parse_numeric(
            point.value
        )

        if point_date is None:
            continue

        if value is None:
            continue

        point.date = point_date

        point.value = value

        cleaned[point_date] = point

    series.points = sorted(
        cleaned.values(),
        key=lambda point: point.date,
    )

    series.points = series.points[
        -MAX_DATA_POINTS:
    ]

    return series


# ---------------------------------------------------------------------------
# FRED
# ---------------------------------------------------------------------------

FRED_API_URL = (
    "https://api.stlouisfed.org/fred/series/observations"
)


def fetch_fred_series(
    series_id: str,
    name: str | None = None,
    unit: str = "",
    start_date: str | None = None,
    end_date: str | None = None,
) -> EconomicSeries | None:
    """
    Retrieve a time series from the Federal Reserve Economic Data API.

    A FRED API key is required.

    The key should be stored as:

        FRED_API_KEY

    in the environment/GitHub Actions secrets.
    """

    api_key = os.getenv(
        "FRED_API_KEY"
    )

    if not api_key:

        logger.warning(
            "FRED_API_KEY is not configured."
        )

        return None

    if not series_id:

        return None

    params: dict[str, Any] = {
        "series_id": series_id,
        "api_key": api_key,
        "file_type": "json",
        "sort_order": "asc",
    }

    if start_date:

        params[
            "observation_start"
        ] = start_date

    if end_date:

        params[
            "observation_end"
        ] = end_date

    response = make_request(
        FRED_API_URL,
        params=params,
    )

    if response is None:
        return None

    try:

        payload = response.json()

    except ValueError:

        logger.error(
            "FRED returned invalid JSON."
        )

        return None

    observations = payload.get(
        "observations",
        [],
    )

    points: list[DataPoint] = []

    for observation in observations:

        observation_date = (
            normalise_date(
                observation.get(
                    "date"
                )
            )
        )

        value = parse_numeric(
            observation.get(
                "value"
            )
        )

        if (
            observation_date is None
            or value is None
        ):
            continue

        points.append(
            DataPoint(
                date=observation_date,
                value=value,
                label=observation_date,
                source="Federal Reserve Economic Data (FRED)",
            )
        )

    series = EconomicSeries(
        name=name or series_id,
        identifier=series_id,
        unit=unit,
        source="FRED",
        points=points,
    )

    return clean_series(
        series
    )


# ---------------------------------------------------------------------------
# Example FRED indicators
# ---------------------------------------------------------------------------

def get_us_inflation(
    lookback_days: int = DEFAULT_LOOKBACK_DAYS,
) -> EconomicSeries | None:
    """
    Retrieve the US CPI series.

    CPIAUCSL = Consumer Price Index for All Urban Consumers.
    """

    start = (
        date.today()
        - timedelta(
            days=lookback_days
        )
    ).isoformat()

    return fetch_fred_series(
        series_id="CPIAUCSL",
        name="US Consumer Price Index",
        unit="index",
        start_date=start,
    )


def get_us_unemployment(
    lookback_days: int = DEFAULT_LOOKBACK_DAYS,
) -> EconomicSeries | None:
    """
    Retrieve the US unemployment rate.
    """

    start = (
        date.today()
        - timedelta(
            days=lookback_days
        )
    ).isoformat()

    return fetch_fred_series(
        series_id="UNRATE",
        name="US Unemployment Rate",
        unit="percent",
        start_date=start,
    )


def get_us_federal_funds_rate(
    lookback_days: int = DEFAULT_LOOKBACK_DAYS,
) -> EconomicSeries | None:
    """
    Retrieve the effective federal funds rate.
    """

    start = (
        date.today()
        - timedelta(
            days=lookback_days
        )
    ).isoformat()

    return fetch_fred_series(
        series_id="FEDFUNDS",
        name="US Federal Funds Rate",
        unit="percent",
        start_date=start,
    )


# ---------------------------------------------------------------------------
# Exchange rates
# ---------------------------------------------------------------------------

ECB_EXCHANGE_RATE_URL = (
    "https://data-api.ecb.europa.eu/service/data"
)


def fetch_ecb_exchange_rate(
    currency: str,
    start_date: str | None = None,
    end_date: str | None = None,
) -> EconomicSeries | None:
    """
    Retrieve an ECB euro exchange-rate series.

    The returned value represents:

        1 EUR = X units of the requested currency.
    """

    currency = currency.upper().strip()

    if not currency:
        return None

    url = (
        f"{ECB_EXCHANGE_RATE_URL}"
        f"/EXR/D.{currency}.EUR.SP00.A"
    )

    params: dict[str, Any] = {
        "format": "jsondata",
    }

    if start_date:

        params[
            "startPeriod"
        ] = start_date

    if end_date:

        params[
            "endPeriod"
        ] = end_date

    response = make_request(
        url,
        params=params,
    )

    if response is None:
        return None

    try:

        payload = response.json()

    except ValueError:

        logger.error(
            "ECB returned invalid JSON."
        )

        return None

    data_sets = payload.get(
        "dataSets",
        [],
    )

    if not data_sets:
        return None

    series_data = (
        data_sets[0]
        .get(
            "series",
            {}
        )
    )

    points: list[DataPoint] = []

    for series_values in series_data.values():

        observations = (
            series_values.get(
                "observations",
                {}
            )
        )

        for observation_index, values in (
            observations.items()
        ):

            try:

                observation_index = int(
                    observation_index
                )

            except ValueError:

                continue

            value = (
                values[0]
                if values
                else None
            )

            value = parse_numeric(
                value
            )

            if value is None:
                continue

            # ECB JSON-stat data uses a dimension index rather than
            # directly storing the date beside each observation.
            dates = (
                payload
                .get(
                    "structure",
                    {}
                )
                .get(
                    "dimensions",
                    {}
                )
                .get(
                    "observation",
                    []
                )
            )

            # If the API format changes or the observation dimension
            # cannot be recovered, skip this point rather than guessing.
            if not dates:
                continue

    # The ECB API has changed its JSON structures over time. If parsing
    # cannot be completed reliably, return None rather than creating
    # potentially misleading data.
    if not points:

        logger.warning(
            "ECB exchange-rate response could not be "
            "reliably converted into observations."
        )

        return None

    return clean_series(
        EconomicSeries(
            name=f"EUR/{currency}",
            identifier=currency,
            unit=f"{currency} per EUR",
            source="European Central Bank",
            points=points,
        )
    )


# ---------------------------------------------------------------------------
# Generic external series
# ---------------------------------------------------------------------------

def fetch_json_series(
    url: str,
    name: str,
    identifier: str,
    unit: str,
    date_field: str,
    value_field: str,
    source: str,
    params: dict[str, Any] | None = None,
) -> EconomicSeries | None:
    """
    Generic helper for APIs returning a simple list of observations.

    Expected structure:

        [
            {
                "date": "...",
                "value": 123
            }
        ]

    This is useful for adding future providers without duplicating
    request/validation logic.
    """

    response = make_request(
        url,
        params=params,
    )

    if response is None:
        return None

    try:

        payload = response.json()

    except ValueError:

        logger.error(
            "External data provider returned invalid JSON: %s",
            source,
        )

        return None

    if isinstance(
        payload,
        dict,
    ):

        # Common API convention.
        observations = payload.get(
            "data",
            payload.get(
                "observations",
                []
            ),
        )

    elif isinstance(
        payload,
        list,
    ):

        observations = payload

    else:

        observations = []

    if not isinstance(
        observations,
        list,
    ):
        return None

    points: list[DataPoint] = []

    for observation in observations:

        if not isinstance(
            observation,
            dict,
        ):
            continue

        point_date = normalise_date(
            observation.get(
                date_field
            )
        )

        value = parse_numeric(
            observation.get(
                value_field
            )
        )

        if (
            point_date is None
            or value is None
        ):
            continue

        points.append(
            DataPoint(
                date=point_date,
                value=value,
                label=point_date,
                source=source,
            )
        )

    return clean_series(
        EconomicSeries(
            name=name,
            identifier=identifier,
            unit=unit,
            source=source,
            points=points,
        )
    )


# ---------------------------------------------------------------------------
# Series statistics
# ---------------------------------------------------------------------------

def latest_value(
    series: EconomicSeries | None,
) -> float | None:
    """
    Return the latest observation.
    """

    if (
        series is None
        or not series.points
    ):
        return None

    return series.points[-1].value


def previous_value(
    series: EconomicSeries | None,
) -> float | None:
    """
    Return the observation immediately preceding the latest.
    """

    if (
        series is None
        or len(series.points) < 2
    ):
        return None

    return series.points[-2].value


def calculate_change(
    series: EconomicSeries | None,
) -> float | None:
    """
    Calculate the absolute change from the previous observation.
    """

    current = latest_value(
        series
    )

    previous = previous_value(
        series
    )

    if (
        current is None
        or previous is None
    ):
        return None

    return current - previous


def calculate_percentage_change(
    series: EconomicSeries | None,
) -> float | None:
    """
    Calculate percentage change from the previous observation.
    """

    current = latest_value(
        series
    )

    previous = previous_value(
        series
    )

    if (
        current is None
        or previous is None
        or previous == 0
    ):
        return None

    return (
        (current - previous)
        / previous
    ) * 100


# ---------------------------------------------------------------------------
# Chart-ready conversion
# ---------------------------------------------------------------------------

def series_to_chart_data(
    series: EconomicSeries | None,
) -> dict[str, Any] | None:
    """
    Convert an EconomicSeries into a generic structure understood by the
    chart generator.
    """

    if series is None:
        return None

    if not series.points:
        return None

    return {
        "name": series.name,
        "identifier": series.identifier,
        "unit": series.unit,
        "source": series.source,
        "dates": [
            point.date
            for point in series.points
        ],
        "values": [
            point.value
            for point in series.points
        ],
    }


# ---------------------------------------------------------------------------
# Weekly data collection
# ---------------------------------------------------------------------------

def collect_standard_market_data() -> dict[
    str,
    EconomicSeries,
]:
    """
    Collect the standard set of quantitative indicators used by the
    newsletter.

    Failed individual sources do not cause the entire newsletter to
    fail.
    """

    data: dict[
        str,
        EconomicSeries,
    ] = {}

    collectors = {
        "us_inflation": get_us_inflation,
        "us_unemployment": get_us_unemployment,
        "us_federal_funds_rate": (
            get_us_federal_funds_rate
        ),
    }

    for identifier, collector in collectors.items():

        try:

            series = collector()

        except Exception:

            logger.exception(
                "Failed to collect %s.",
                identifier,
            )

            continue

        if series is not None:

            data[
                identifier
            ] = series

    logger.info(
        "Collected %d market/economic series.",
        len(data),
    )

    return data


# ---------------------------------------------------------------------------
# Summary
# ---------------------------------------------------------------------------

def summarise_series(
    series: EconomicSeries,
) -> dict[str, Any]:
    """
    Produce a compact summary suitable for AI analysis.
    """

    current = latest_value(
        series
    )

    previous = previous_value(
        series
    )

    change = calculate_change(
        series
    )

    percentage_change = (
        calculate_percentage_change(
            series
        )
    )

    return {
        "name": series.name,
        "identifier": series.identifier,
        "unit": series.unit,
        "source": series.source,
        "latest_date": (
            series.points[-1].date
            if series.points
            else None
        ),
        "latest_value": current,
        "previous_value": previous,
        "change": change,
        "percentage_change": (
            percentage_change
        ),
        "observations": len(
            series.points
        ),
    }


def summarise_market_data(
    data: dict[
        str,
        EconomicSeries,
    ],
) -> list[dict[str, Any]]:
    """
    Convert collected series into AI-friendly summaries.
    """

    return [
        summarise_series(
            series
        )
        for series in data.values()
    ]
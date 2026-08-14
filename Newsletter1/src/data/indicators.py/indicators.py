"""
Indicator catalogue for The Strategic Review.

This module defines the economic and market indicators that are useful for
the newsletter's recurring quantitative analysis.

The catalogue separates:

1. WHAT we want to measure;
2. WHERE the data comes from;
3. HOW the data should be interpreted;
4. WHETHER the indicator should normally appear in the newsletter.

The actual data collection is handled by src.data.market_data.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


# ---------------------------------------------------------------------------
# Data structures
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Indicator:
    """
    Definition of a recurring quantitative indicator.
    """

    identifier: str

    name: str

    category: str

    description: str

    unit: str

    provider: str

    provider_identifier: str

    frequency: str = "unknown"

    default_lookback_days: int = 365

    priority: str = "normal"

    chart_type: str = "line"

    interpretation: str = ""

    countries: tuple[str, ...] = ()

    metadata: dict[str, Any] = field(
        default_factory=dict
    )


# ---------------------------------------------------------------------------
# Priority levels
# ---------------------------------------------------------------------------

PRIORITY_CORE = "core"

PRIORITY_HIGH = "high"

PRIORITY_NORMAL = "normal"

PRIORITY_OPTIONAL = "optional"


# ---------------------------------------------------------------------------
# Core US indicators
# ---------------------------------------------------------------------------

US_INFLATION = Indicator(
    identifier="us_inflation",
    name="US Consumer Price Index",
    category="inflation",
    description=(
        "Tracks the broad level of consumer prices in the United States."
    ),
    unit="index",
    provider="FRED",
    provider_identifier="CPIAUCSL",
    frequency="monthly",
    default_lookback_days=730,
    priority=PRIORITY_CORE,
    chart_type="line",
    interpretation=(
        "Useful for assessing inflationary pressure and changes in the "
        "US cost of living. The index itself should generally be paired "
        "with inflation-rate analysis rather than treated as an inflation "
        "rate."
    ),
    countries=("United States",),
)

US_UNEMPLOYMENT = Indicator(
    identifier="us_unemployment",
    name="US Unemployment Rate",
    category="labour",
    description=(
        "Measures the percentage of the US labour force that is unemployed "
        "and actively seeking work."
    ),
    unit="percent",
    provider="FRED",
    provider_identifier="UNRATE",
    frequency="monthly",
    default_lookback_days=730,
    priority=PRIORITY_CORE,
    chart_type="line",
    interpretation=(
        "Rising unemployment can indicate weakening labour-market "
        "conditions, while falling unemployment generally indicates "
        "stronger labour demand."
    ),
    countries=("United States",),
)

US_FEDERAL_FUNDS_RATE = Indicator(
    identifier="us_federal_funds_rate",
    name="US Federal Funds Rate",
    category="monetary_policy",
    description=(
        "Measures the effective federal funds rate in the United States."
    ),
    unit="percent",
    provider="FRED",
    provider_identifier="FEDFUNDS",
    frequency="monthly",
    default_lookback_days=1095,
    priority=PRIORITY_CORE,
    chart_type="line",
    interpretation=(
        "Provides context for US monetary policy and global financial "
        "conditions."
    ),
    countries=("United States",),
)


# ---------------------------------------------------------------------------
# Additional US indicators
# ---------------------------------------------------------------------------

US_10_YEAR_TREASURY = Indicator(
    identifier="us_10y_treasury",
    name="US 10-Year Treasury Yield",
    category="bonds",
    description=(
        "Tracks the market yield on the US 10-year Treasury security."
    ),
    unit="percent",
    provider="FRED",
    provider_identifier="DGS10",
    frequency="daily",
    default_lookback_days=365,
    priority=PRIORITY_HIGH,
    chart_type="line",
    interpretation=(
        "Useful as a benchmark for global borrowing costs, investor "
        "expectations and long-term US interest rates."
    ),
    countries=("United States",),
)

US_2_YEAR_TREASURY = Indicator(
    identifier="us_2y_treasury",
    name="US 2-Year Treasury Yield",
    category="bonds",
    description=(
        "Tracks the market yield on the US 2-year Treasury security."
    ),
    unit="percent",
    provider="FRED",
    provider_identifier="DGS2",
    frequency="daily",
    default_lookback_days=365,
    priority=PRIORITY_HIGH,
    chart_type="line",
    interpretation=(
        "Useful for understanding expectations around near-term US "
        "monetary policy."
    ),
    countries=("United States",),
)

US_REAL_GDP = Indicator(
    identifier="us_real_gdp",
    name="US Real GDP",
    category="growth",
    description=(
        "Measures inflation-adjusted US economic output."
    ),
    unit="billions of chained dollars",
    provider="FRED",
    provider_identifier="GDPC1",
    frequency="quarterly",
    default_lookback_days=1825,
    priority=PRIORITY_HIGH,
    chart_type="line",
    interpretation=(
        "Useful for assessing the underlying trajectory of US economic "
        "activity."
    ),
    countries=("United States",),
)


# ---------------------------------------------------------------------------
# Commodities
# ---------------------------------------------------------------------------

OIL_WTI = Indicator(
    identifier="oil_wti",
    name="WTI Crude Oil",
    category="commodities",
    description=(
        "Tracks the price of West Texas Intermediate crude oil."
    ),
    unit="USD per barrel",
    provider="FRED",
    provider_identifier="DCOILWTICO",
    frequency="daily",
    default_lookback_days=365,
    priority=PRIORITY_HIGH,
    chart_type="line",
    interpretation=(
        "Oil prices are particularly relevant to inflation, energy "
        "security, major exporters, transport costs and geopolitical "
        "developments."
    ),
    countries=(
        "United States",
        "Saudi Arabia",
        "Russia",
        "Other oil producers",
    ),
)

OIL_BRENT = Indicator(
    identifier="oil_brent",
    name="Brent Crude Oil",
    category="commodities",
    description=(
        "Tracks the international benchmark price for Brent crude oil."
    ),
    unit="USD per barrel",
    provider="FRED",
    provider_identifier="DCOILBRENTEU",
    frequency="daily",
    default_lookback_days=365,
    priority=PRIORITY_HIGH,
    chart_type="line",
    interpretation=(
        "Brent is particularly useful for analysing international energy "
        "markets and geopolitical supply disruptions."
    ),
)

GOLD_PRICE = Indicator(
    identifier="gold_price",
    name="Gold Price",
    category="commodities",
    description=(
        "Tracks the market price of gold."
    ),
    unit="USD",
    provider="FRED",
    provider_identifier="GOLDAMGBD228NLBM",
    frequency="daily",
    default_lookback_days=365,
    priority=PRIORITY_NORMAL,
    chart_type="line",
    interpretation=(
        "Gold can provide context on inflation expectations, financial "
        "uncertainty, central-bank demand and geopolitical risk."
    ),
)


# ---------------------------------------------------------------------------
# European indicators
# ---------------------------------------------------------------------------

EURO_AREA_INFLATION = Indicator(
    identifier="euro_area_inflation",
    name="Euro Area Inflation",
    category="inflation",
    description=(
        "Measures consumer-price inflation across the euro area."
    ),
    unit="percent",
    provider="ECB",
    provider_identifier="HICP",
    frequency="monthly",
    default_lookback_days=730,
    priority=PRIORITY_CORE,
    chart_type="line",
    interpretation=(
        "Provides a central measure of price pressure relevant to ECB "
        "monetary policy and European household purchasing power."
    ),
    countries=(
        "Euro Area",
        "European Union",
    ),
)

ECB_POLICY_RATE = Indicator(
    identifier="ecb_policy_rate",
    name="ECB Policy Rate",
    category="monetary_policy",
    description=(
        "Tracks the European Central Bank's key policy interest rate."
    ),
    unit="percent",
    provider="ECB",
    provider_identifier="ECB_POLICY_RATE",
    frequency="daily",
    default_lookback_days=1095,
    priority=PRIORITY_CORE,
    chart_type="line",
    interpretation=(
        "Useful for understanding euro-area monetary policy and its "
        "implications for European borrowing costs."
    ),
    countries=(
        "Euro Area",
        "European Union",
    ),
)

EURO_USD = Indicator(
    identifier="eur_usd",
    name="EUR/USD Exchange Rate",
    category="foreign_exchange",
    description=(
        "Measures the value of the euro relative to the US dollar."
    ),
    unit="USD per EUR",
    provider="ECB",
    provider_identifier="USD",
    frequency="daily",
    default_lookback_days=365,
    priority=PRIORITY_HIGH,
    chart_type="line",
    interpretation=(
        "Useful for analysing European trade competitiveness, imported "
        "inflation and transatlantic financial conditions."
    ),
    countries=(
        "Euro Area",
        "United States",
    ),
)


# ---------------------------------------------------------------------------
# Mexico indicators
# ---------------------------------------------------------------------------

MEXICO_INFLATION = Indicator(
    identifier="mexico_inflation",
    name="Mexico Inflation",
    category="inflation",
    description=(
        "Measures consumer-price inflation in Mexico."
    ),
    unit="percent",
    provider="INEGI",
    provider_identifier="INPC",
    frequency="monthly",
    default_lookback_days=730,
    priority=PRIORITY_HIGH,
    chart_type="line",
    interpretation=(
        "Important for understanding Mexican monetary policy, household "
        "purchasing power and economic conditions."
    ),
    countries=("Mexico",),
)

MEXICO_POLICY_RATE = Indicator(
    identifier="mexico_policy_rate",
    name="Banco de México Policy Rate",
    category="monetary_policy",
    description=(
        "Tracks the key policy interest rate set by Banco de México."
    ),
    unit="percent",
    provider="Banco de México",
    provider_identifier="MEX_POLICY_RATE",
    frequency="daily",
    default_lookback_days=1095,
    priority=PRIORITY_HIGH,
    chart_type="line",
    interpretation=(
        "Provides context for Mexican monetary policy, inflation "
        "management and domestic financial conditions."
    ),
    countries=("Mexico",),
)

MEXICO_USD = Indicator(
    identifier="mxn_usd",
    name="Mexican Peso / US Dollar",
    category="foreign_exchange",
    description=(
        "Tracks the Mexican peso against the US dollar."
    ),
    unit="MXN per USD",
    provider="ECB",
    provider_identifier="MXN",
    frequency="daily",
    default_lookback_days=365,
    priority=PRIORITY_HIGH,
    chart_type="line",
    interpretation=(
        "Useful for analysing Mexican trade, imported inflation, "
        "remittances and US-Mexico economic relations."
    ),
    countries=(
        "Mexico",
        "United States",
    ),
)


# ---------------------------------------------------------------------------
# Asia indicators
# ---------------------------------------------------------------------------

JAPAN_YEN_USD = Indicator(
    identifier="jpy_usd",
    name="Japanese Yen / US Dollar",
    category="foreign_exchange",
    description=(
        "Tracks the Japanese yen against the US dollar."
    ),
    unit="JPY per USD",
    provider="ECB",
    provider_identifier="JPY",
    frequency="daily",
    default_lookback_days=365,
    priority=PRIORITY_NORMAL,
    chart_type="line",
    interpretation=(
        "Useful for assessing Japanese monetary conditions, export "
        "competitiveness and broader Asian financial-market movements."
    ),
    countries=("Japan", "United States"),
)

CHINA_YUAN_USD = Indicator(
    identifier="cny_usd",
    name="Chinese Yuan / US Dollar",
    category="foreign_exchange",
    description=(
        "Tracks the Chinese yuan relative to the US dollar."
    ),
    unit="CNY per USD",
    provider="ECB",
    provider_identifier="CNY",
    frequency="daily",
    default_lookback_days=365,
    priority=PRIORITY_HIGH,
    chart_type="line",
    interpretation=(
        "Relevant to Chinese trade competitiveness, financial conditions "
        "and US-China economic relations."
    ),
    countries=(
        "China",
        "United States",
    ),
)


# ---------------------------------------------------------------------------
# Indicator catalogue
# ---------------------------------------------------------------------------

ALL_INDICATORS = (
    US_INFLATION,
    US_UNEMPLOYMENT,
    US_FEDERAL_FUNDS_RATE,
    US_10_YEAR_TREASURY,
    US_2_YEAR_TREASURY,
    US_REAL_GDP,
    OIL_WTI,
    OIL_BRENT,
    GOLD_PRICE,
    EURO_AREA_INFLATION,
    ECB_POLICY_RATE,
    EURO_USD,
    MEXICO_INFLATION,
    MEXICO_POLICY_RATE,
    MEXICO_USD,
    JAPAN_YEN_USD,
    CHINA_YUAN_USD,
)


INDICATOR_MAP = {
    indicator.identifier: indicator
    for indicator in ALL_INDICATORS
}


# ---------------------------------------------------------------------------
# Lookup functions
# ---------------------------------------------------------------------------

def get_indicator(
    identifier: str,
) -> Indicator | None:
    """
    Retrieve an indicator by identifier.
    """

    return INDICATOR_MAP.get(
        identifier
    )


def get_indicators(
    identifiers: list[str],
) -> list[Indicator]:
    """
    Retrieve several indicators while ignoring unknown identifiers.
    """

    indicators: list[
        Indicator
    ] = []

    for identifier in identifiers:

        indicator = get_indicator(
            identifier
        )

        if indicator is not None:

            indicators.append(
                indicator
            )

    return indicators


def get_core_indicators() -> list[Indicator]:
    """
    Return indicators marked as core.
    """

    return [
        indicator
        for indicator in ALL_INDICATORS
        if indicator.priority
        == PRIORITY_CORE
    ]


def get_high_priority_indicators() -> list[Indicator]:
    """
    Return core and high-priority indicators.
    """

    return [
        indicator
        for indicator in ALL_INDICATORS
        if indicator.priority
        in {
            PRIORITY_CORE,
            PRIORITY_HIGH,
        }
    ]


# ---------------------------------------------------------------------------
# Category lookup
# ---------------------------------------------------------------------------

def get_indicators_by_category(
    category: str,
) -> list[Indicator]:
    """
    Return all indicators in a category.
    """

    category = (
        category.strip().lower()
    )

    return [
        indicator
        for indicator in ALL_INDICATORS
        if indicator.category.lower()
        == category
    ]


def get_categories() -> list[str]:
    """
    Return all unique indicator categories.
    """

    return sorted(
        {
            indicator.category
            for indicator in ALL_INDICATORS
        }
    )


# ---------------------------------------------------------------------------
# Geographic lookup
# ---------------------------------------------------------------------------

def get_indicators_for_country(
    country: str,
) -> list[Indicator]:
    """
    Return indicators relevant to a particular country.
    """

    country = (
        country.strip().lower()
    )

    return [
        indicator
        for indicator in ALL_INDICATORS
        if any(
            country
            == supported.lower()
            for supported
            in indicator.countries
        )
    ]


# ---------------------------------------------------------------------------
# Newsletter selection
# ---------------------------------------------------------------------------

def select_indicators_for_issue(
    countries: list[str] | None = None,
    categories: list[str] | None = None,
    maximum: int = 8,
) -> list[Indicator]:
    """
    Select a sensible set of indicators for a particular newsletter issue.

    Selection prioritises core and high-priority indicators while allowing
    the issue's research focus to determine the final mix.
    """

    candidates = list(
        ALL_INDICATORS
    )

    if countries:

        country_set = {
            country.lower()
            for country in countries
        }

        country_candidates = [
            indicator
            for indicator in candidates
            if any(
                country.lower()
                in country_set
                for country
                in indicator.countries
            )
        ]

        if country_candidates:

            candidates = (
                country_candidates
            )

    if categories:

        category_set = {
            category.lower()
            for category in categories
        }

        category_candidates = [
            indicator
            for indicator in candidates
            if indicator.category.lower()
            in category_set
        ]

        if category_candidates:

            candidates = (
                category_candidates
            )

    priority_order = {
        PRIORITY_CORE: 0,
        PRIORITY_HIGH: 1,
        PRIORITY_NORMAL: 2,
        PRIORITY_OPTIONAL: 3,
    }

    candidates.sort(
        key=lambda indicator: (
            priority_order.get(
                indicator.priority,
                99,
            ),
            indicator.name,
        )
    )

    return candidates[
        :maximum
    ]


# ---------------------------------------------------------------------------
# AI context
# ---------------------------------------------------------------------------

def indicator_to_prompt_context(
    indicator: Indicator,
) -> str:
    """
    Convert an indicator definition into concise AI-readable context.
    """

    lines = [
        f"Indicator: {indicator.name}",
        f"Category: {indicator.category}",
        f"Unit: {indicator.unit}",
        f"Provider: {indicator.provider}",
        (
            "Description: "
            f"{indicator.description}"
        ),
    ]

    if indicator.interpretation:

        lines.append(
            "Interpretation: "
            + indicator.interpretation
        )

    if indicator.countries:

        lines.append(
            "Relevant areas: "
            + ", ".join(
                indicator.countries
            )
        )

    return "\n".join(
        lines
    )


def indicators_to_prompt_context(
    indicators: list[Indicator],
) -> str:
    """
    Build AI-readable context for multiple indicators.
    """

    if not indicators:

        return ""

    return "\n\n".join(
        indicator_to_prompt_context(
            indicator
        )
        for indicator in indicators
    )
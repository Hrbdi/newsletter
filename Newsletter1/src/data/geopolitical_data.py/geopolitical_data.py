"""
Geopolitical reference data for The Strategic Review.

This module provides structured reference information about:

- countries;
- regions;
- international organisations and blocs;
- major geopolitical relationships;
- strategic themes;
- newsletter areas of focus.

This is reference data, not live geopolitical analysis.

Live events must always come from the research/news collection layer.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


# ---------------------------------------------------------------------------
# Data structures
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Country:
    """
    Static reference information about a country.
    """

    code: str

    name: str

    region: str

    subregion: str

    newsletter_priority: str = "normal"

    aliases: tuple[str, ...] = ()

    organisations: tuple[str, ...] = ()

    strategic_themes: tuple[str, ...] = ()

    metadata: dict[str, Any] = field(
        default_factory=dict
    )


@dataclass(frozen=True)
class Organisation:
    """
    International organisation, alliance, institution or geopolitical bloc.
    """

    identifier: str

    name: str

    organisation_type: str

    description: str

    members: tuple[str, ...] = ()

    headquarters: str | None = None

    strategic_themes: tuple[str, ...] = ()

    aliases: tuple[str, ...] = ()


@dataclass(frozen=True)
class Relationship:
    """
    Reference description of a geopolitical relationship.

    This should never be treated as a live assessment. It provides context
    for interpreting current events.
    """

    first_party: str

    second_party: str

    relationship_type: str

    description: str

    strategic_themes: tuple[str, ...] = ()

    metadata: dict[str, Any] = field(
        default_factory=dict
    )


@dataclass(frozen=True)
class Region:
    """
    Geographic/editorial region.
    """

    identifier: str

    name: str

    countries: tuple[str, ...]

    newsletter_priority: str = "normal"

    strategic_themes: tuple[str, ...] = ()


# ---------------------------------------------------------------------------
# Priority levels
# ---------------------------------------------------------------------------

PRIORITY_PRIMARY = "primary"

PRIORITY_HIGH = "high"

PRIORITY_NORMAL = "normal"

PRIORITY_LOW = "low"


# ---------------------------------------------------------------------------
# Countries — Americas
# ---------------------------------------------------------------------------

MEXICO = Country(
    code="MEX",
    name="Mexico",
    region="Americas",
    subregion="North America",
    newsletter_priority=PRIORITY_PRIMARY,
    aliases=(
        "Mexican",
        "Mexican government",
    ),
    organisations=(
        "UN",
        "WTO",
        "G20",
        "OECD",
        "USMCA",
    ),
    strategic_themes=(
        "US-Mexico relations",
        "USMCA",
        "trade",
        "migration",
        "border security",
        "cartels",
        "nearshoring",
        "manufacturing",
        "energy",
        "Latin America",
        "China-Mexico relations",
    ),
)

UNITED_STATES = Country(
    code="USA",
    name="United States",
    region="Americas",
    subregion="North America",
    newsletter_priority=PRIORITY_PRIMARY,
    aliases=(
        "US",
        "USA",
        "United States",
        "American",
        "Washington",
        "White House",
    ),
    organisations=(
        "NATO",
        "G7",
        "G20",
        "UN",
        "WTO",
        "OECD",
        "USMCA",
    ),
    strategic_themes=(
        "foreign policy",
        "trade",
        "China",
        "Russia",
        "Europe",
        "NATO",
        "Middle East",
        "Mexico",
        "Canada",
        "technology",
        "sanctions",
        "dollar",
        "energy",
    ),
)

CANADA = Country(
    code="CAN",
    name="Canada",
    region="Americas",
    subregion="North America",
    newsletter_priority=PRIORITY_NORMAL,
    aliases=(
        "Canadian",
        "Ottawa",
    ),
    organisations=(
        "NATO",
        "G7",
        "G20",
        "UN",
        "WTO",
        "USMCA",
    ),
    strategic_themes=(
        "US-Canada relations",
        "trade",
        "Arctic",
        "energy",
        "NATO",
    ),
)

BRAZIL = Country(
    code="BRA",
    name="Brazil",
    region="Americas",
    subregion="South America",
    newsletter_priority=PRIORITY_NORMAL,
    aliases=(
        "Brazilian",
        "Brasília",
    ),
    organisations=(
        "BRICS",
        "G20",
        "UN",
        "WTO",
        "Mercosur",
    ),
    strategic_themes=(
        "BRICS",
        "Latin America",
        "China",
        "trade",
        "Amazon",
        "energy",
        "agriculture",
    ),
)


# ---------------------------------------------------------------------------
# Countries — Europe
# ---------------------------------------------------------------------------

UNITED_KINGDOM = Country(
    code="GBR",
    name="United Kingdom",
    region="Europe",
    subregion="Northern Europe",
    newsletter_priority=PRIORITY_HIGH,
    aliases=(
        "UK",
        "Britain",
        "British",
        "London",
        "Westminster",
    ),
    organisations=(
        "NATO",
        "G7",
        "G20",
        "UN",
        "WTO",
        "OECD",
    ),
    strategic_themes=(
        "Europe",
        "NATO",
        "Russia",
        "Ukraine",
        "trade",
        "US-UK relations",
        "Commonwealth",
        "financial markets",
    ),
)

FRANCE = Country(
    code="FRA",
    name="France",
    region="Europe",
    subregion="Western Europe",
    newsletter_priority=PRIORITY_HIGH,
    aliases=(
        "French",
        "Paris",
    ),
    organisations=(
        "EU",
        "NATO",
        "G7",
        "G20",
        "UN",
        "WTO",
    ),
    strategic_themes=(
        "European strategic autonomy",
        "EU",
        "NATO",
        "Russia",
        "Ukraine",
        "Africa",
        "defence",
        "nuclear policy",
    ),
)

GERMANY = Country(
    code="DEU",
    name="Germany",
    region="Europe",
    subregion="Western Europe",
    newsletter_priority=PRIORITY_HIGH,
    aliases=(
        "German",
        "Berlin",
    ),
    organisations=(
        "EU",
        "NATO",
        "G7",
        "G20",
        "UN",
        "WTO",
    ),
    strategic_themes=(
        "EU",
        "European economy",
        "Russia",
        "Ukraine",
        "China",
        "trade",
        "energy",
        "defence",
    ),
)

SPAIN = Country(
    code="ESP",
    name="Spain",
    region="Europe",
    subregion="Southern Europe",
    newsletter_priority=PRIORITY_HIGH,
    aliases=(
        "Spanish",
        "Madrid",
    ),
    organisations=(
        "EU",
        "NATO",
        "UN",
        "G20",
        "WTO",
    ),
    strategic_themes=(
        "EU",
        "Mediterranean",
        "Latin America",
        "North Africa",
        "energy",
        "migration",
        "NATO",
    ),
)

ITALY = Country(
    code="ITA",
    name="Italy",
    region="Europe",
    subregion="Southern Europe",
    newsletter_priority=PRIORITY_NORMAL,
    aliases=(
        "Italian",
        "Rome",
    ),
    organisations=(
        "EU",
        "NATO",
        "G7",
        "G20",
        "UN",
        "WTO",
    ),
    strategic_themes=(
        "EU",
        "Mediterranean",
        "North Africa",
        "migration",
        "energy",
        "trade",
    ),
)

POLAND = Country(
    code="POL",
    name="Poland",
    region="Europe",
    subregion="Central Europe",
    newsletter_priority=PRIORITY_HIGH,
    aliases=(
        "Polish",
        "Warsaw",
    ),
    organisations=(
        "EU",
        "NATO",
        "UN",
    ),
    strategic_themes=(
        "Russia",
        "Ukraine",
        "NATO",
        "EU",
        "Eastern Europe",
        "defence",
    ),
)

UKRAINE = Country(
    code="UKR",
    name="Ukraine",
    region="Europe",
    subregion="Eastern Europe",
    newsletter_priority=PRIORITY_HIGH,
    aliases=(
        "Ukrainian",
        "Kyiv",
        "Kiev",
    ),
    organisations=(
        "UN",
    ),
    strategic_themes=(
        "Russia",
        "war",
        "NATO",
        "EU",
        "energy",
        "security",
    ),
)

RUSSIA = Country(
    code="RUS",
    name="Russia",
    region="Europe",
    subregion="Eastern Europe",
    newsletter_priority=PRIORITY_HIGH,
    aliases=(
        "Russian",
        "Moscow",
        "Kremlin",
    ),
    organisations=(
        "UN",
        "BRICS",
        "G20",
        "SCO",
    ),
    strategic_themes=(
        "Ukraine",
        "NATO",
        "Europe",
        "energy",
        "China",
        "sanctions",
        "Arctic",
        "Central Asia",
    ),
)


# ---------------------------------------------------------------------------
# Countries — Asia
# ---------------------------------------------------------------------------

CHINA = Country(
    code="CHN",
    name="China",
    region="Asia",
    subregion="East Asia",
    newsletter_priority=PRIORITY_PRIMARY,
    aliases=(
        "Chinese",
        "Beijing",
        "PRC",
    ),
    organisations=(
        "BRICS",
        "G20",
        "UN",
        "WTO",
        "SCO",
    ),
    strategic_themes=(
        "US-China relations",
        "Taiwan",
        "trade",
        "technology",
        "BRICS",
        "South China Sea",
        "Belt and Road",
        "semiconductors",
        "energy",
    ),
)

JAPAN = Country(
    code="JPN",
    name="Japan",
    region="Asia",
    subregion="East Asia",
    newsletter_priority=PRIORITY_HIGH,
    aliases=(
        "Japanese",
        "Tokyo",
    ),
    organisations=(
        "G7",
        "G20",
        "UN",
        "WTO",
    ),
    strategic_themes=(
        "China",
        "Taiwan",
        "US-Japan relations",
        "Indo-Pacific",
        "trade",
        "technology",
        "defence",
    ),
)

INDIA = Country(
    code="IND",
    name="India",
    region="Asia",
    subregion="South Asia",
    newsletter_priority=PRIORITY_HIGH,
    aliases=(
        "Indian",
        "New Delhi",
    ),
    organisations=(
        "BRICS",
        "G20",
        "UN",
        "WTO",
        "SCO",
    ),
    strategic_themes=(
        "China",
        "Pakistan",
        "BRICS",
        "Russia",
        "Indo-Pacific",
        "trade",
        "technology",
        "energy",
    ),
)

SOUTH_KOREA = Country(
    code="KOR",
    name="South Korea",
    region="Asia",
    subregion="East Asia",
    newsletter_priority=PRIORITY_NORMAL,
    aliases=(
        "South Korean",
        "Korean",
        "Seoul",
        "Republic of Korea",
    ),
    organisations=(
        "G20",
        "UN",
        "WTO",
    ),
    strategic_themes=(
        "North Korea",
        "China",
        "US-South Korea relations",
        "semiconductors",
        "trade",
        "Indo-Pacific",
    ),
)

NORTH_KOREA = Country(
    code="PRK",
    name="North Korea",
    region="Asia",
    subregion="East Asia",
    newsletter_priority=PRIORITY_NORMAL,
    aliases=(
        "North Korean",
        "DPRK",
        "Pyongyang",
    ),
    organisations=(
        "UN",
    ),
    strategic_themes=(
        "South Korea",
        "China",
        "Russia",
        "nuclear weapons",
        "missiles",
        "security",
    ),
)

TAIWAN = Country(
    code="TWN",
    name="Taiwan",
    region="Asia",
    subregion="East Asia",
    newsletter_priority=PRIORITY_HIGH,
    aliases=(
        "Taiwanese",
        "Taipei",
        "Republic of China",
    ),
    organisations=(),
    strategic_themes=(
        "China",
        "US-China relations",
        "semiconductors",
        "Indo-Pacific",
        "trade",
        "security",
    ),
)

INDONESIA = Country(
    code="IDN",
    name="Indonesia",
    region="Asia",
    subregion="Southeast Asia",
    newsletter_priority=PRIORITY_NORMAL,
    aliases=(
        "Indonesian",
        "Jakarta",
    ),
    organisations=(
        "G20",
        "UN",
        "WTO",
        "ASEAN",
    ),
    strategic_themes=(
        "ASEAN",
        "China",
        "South China Sea",
        "commodities",
        "trade",
        "energy",
    ),
)


# ---------------------------------------------------------------------------
# Countries — Middle East
# ---------------------------------------------------------------------------

ISRAEL = Country(
    code="ISR",
    name="Israel",
    region="Middle East",
    subregion="Levant",
    newsletter_priority=PRIORITY_HIGH,
    aliases=(
        "Israeli",
        "Jerusalem",
    ),
    organisations=(
        "UN",
        "OECD",
    ),
    strategic_themes=(
        "Middle East",
        "Gaza",
        "Iran",
        "Lebanon",
        "United States",
        "security",
        "energy",
    ),
)

IRAN = Country(
    code="IRN",
    name="Iran",
    region="Middle East",
    subregion="Western Asia",
    newsletter_priority=PRIORITY_HIGH,
    aliases=(
        "Iranian",
        "Tehran",
        "Islamic Republic",
    ),
    organisations=(
        "BRICS",
        "SCO",
        "UN",
    ),
    strategic_themes=(
        "nuclear programme",
        "Israel",
        "United States",
        "Gulf",
        "energy",
        "sanctions",
        "Russia",
        "China",
    ),
)

SAUDI_ARABIA = Country(
    code="SAU",
    name="Saudi Arabia",
    region="Middle East",
    subregion="Arabian Peninsula",
    newsletter_priority=PRIORITY_HIGH,
    aliases=(
        "Saudi",
        "Saudi Arabian",
        "Riyadh",
    ),
    organisations=(
        "G20",
        "GCC",
        "BRICS",
        "UN",
    ),
    strategic_themes=(
        "oil",
        "OPEC+",
        "United States",
        "Iran",
        "China",
        "Gulf",
        "energy",
    ),
)

UNITED_ARAB_EMIRATES = Country(
    code="ARE",
    name="United Arab Emirates",
    region="Middle East",
    subregion="Arabian Peninsula",
    newsletter_priority=PRIORITY_NORMAL,
    aliases=(
        "UAE",
        "Emirati",
        "Abu Dhabi",
        "Dubai",
    ),
    organisations=(
        "GCC",
        "BRICS",
        "UN",
    ),
    strategic_themes=(
        "Gulf",
        "trade",
        "energy",
        "Iran",
        "China",
        "finance",
    ),
)


# ---------------------------------------------------------------------------
# Organisations and blocs
# ---------------------------------------------------------------------------

EU = Organisation(
    identifier="EU",
    name="European Union",
    organisation_type="political_and_economic_union",
    description=(
        "A political and economic union of European member states."
    ),
    members=(
        "Spain",
        "France",
        "Germany",
        "Italy",
        "Poland",
        "Other EU member states",
    ),
    headquarters="Brussels",
    strategic_themes=(
        "European integration",
        "trade",
        "sanctions",
        "energy",
        "migration",
        "defence",
        "European economy",
    ),
    aliases=(
        "European Union",
        "EU",
        "Brussels",
    ),
)

NATO = Organisation(
    identifier="NATO",
    name="NATO",
    organisation_type="military_alliance",
    description=(
        "A transatlantic collective-defence alliance."
    ),
    members=(
        "United States",
        "United Kingdom",
        "France",
        "Germany",
        "Spain",
        "Poland",
        "Canada",
        "Other NATO members",
    ),
    headquarters="Brussels",
    strategic_themes=(
        "collective defence",
        "Russia",
        "Ukraine",
        "European security",
        "United States",
        "military spending",
    ),
    aliases=(
        "North Atlantic Treaty Organization",
        "North Atlantic Treaty Organisation",
    ),
)

BRICS = Organisation(
    identifier="BRICS",
    name="BRICS",
    organisation_type="intergovernmental_group",
    description=(
        "A grouping of major emerging economies and other participating "
        "states seeking greater cooperation and influence in global affairs."
    ),
    members=(
        "Brazil",
        "China",
        "India",
        "Russia",
        "Iran",
        "Saudi Arabia",
        "United Arab Emirates",
        "Other members and partners",
    ),
    strategic_themes=(
        "global south",
        "trade",
        "alternative financial systems",
        "de-dollarisation",
        "energy",
        "multipolarity",
    ),
    aliases=(
        "BRICS",
        "BRICS+",
    ),
)

G7 = Organisation(
    identifier="G7",
    name="G7",
    organisation_type="economic_and_political_group",
    description=(
        "A forum of major advanced economies coordinating on economic, "
        "financial and geopolitical issues."
    ),
    members=(
        "United States",
        "United Kingdom",
        "France",
        "Germany",
        "Italy",
        "Japan",
        "Canada",
    ),
    strategic_themes=(
        "global economy",
        "sanctions",
        "Ukraine",
        "China",
        "trade",
        "technology",
    ),
)

G20 = Organisation(
    identifier="G20",
    name="G20",
    organisation_type="economic_forum",
    description=(
        "A forum bringing together major economies and the European Union "
        "to discuss global economic and financial issues."
    ),
    members=(
        "United States",
        "China",
        "India",
        "Mexico",
        "Brazil",
        "Japan",
        "Germany",
        "France",
        "United Kingdom",
        "Italy",
        "Canada",
        "Russia",
        "Saudi Arabia",
        "Other members",
    ),
    strategic_themes=(
        "global economy",
        "trade",
        "development",
        "financial stability",
        "energy",
        "climate",
    ),
)

UN = Organisation(
    identifier="UN",
    name="United Nations",
    organisation_type="international_organisation",
    description=(
        "The principal global intergovernmental organisation for "
        "international cooperation, peace and security."
    ),
    members=(
        "Most sovereign states",
    ),
    headquarters="New York City",
    strategic_themes=(
        "international security",
        "diplomacy",
        "peacekeeping",
        "international law",
        "humanitarian affairs",
    ),
    aliases=(
        "United Nations",
        "UN",
    ),
)

WTO = Organisation(
    identifier="WTO",
    name="World Trade Organization",
    organisation_type="international_organisation",
    description=(
        "International organisation concerned with global trade rules."
    ),
    members=(
        "Member economies worldwide",
    ),
    headquarters="Geneva",
    strategic_themes=(
        "trade",
        "tariffs",
        "trade disputes",
        "global economy",
    ),
    aliases=(
        "World Trade Organization",
        "WTO",
    ),
)

OECD = Organisation(
    identifier="OECD",
    name="OECD",
    organisation_type="international_organisation",
    description=(
        "International organisation focused on economic policy, "
        "statistics and cooperation."
    ),
    members=(
        "Member countries",
    ),
    headquarters="Paris",
    strategic_themes=(
        "economic policy",
        "trade",
        "development",
        "taxation",
        "statistics",
    ),
    aliases=(
        "Organisation for Economic Co-operation and Development",
    ),
)

ASEAN = Organisation(
    identifier="ASEAN",
    name="ASEAN",
    organisation_type="regional_organisation",
    description=(
        "Regional organisation promoting cooperation among Southeast "
        "Asian states."
    ),
    members=(
        "Indonesia",
        "Other ASEAN member states",
    ),
    headquarters="Jakarta",
    strategic_themes=(
        "Southeast Asia",
        "China",
        "South China Sea",
        "trade",
        "regional security",
    ),
    aliases=(
        "Association of Southeast Asian Nations",
    ),
)

SCO = Organisation(
    identifier="SCO",
    name="Shanghai Cooperation Organisation",
    organisation_type="regional_security_organisation",
    description=(
        "A Eurasian organisation focused on regional security and "
        "cooperation."
    ),
    members=(
        "China",
        "Russia",
        "India",
        "Iran",
        "Other member states",
    ),
    strategic_themes=(
        "Eurasia",
        "security",
        "China",
        "Russia",
        "Central Asia",
    ),
    aliases=(
        "Shanghai Cooperation Organisation",
        "SCO",
    ),
)

GCC = Organisation(
    identifier="GCC",
    name="Gulf Cooperation Council",
    organisation_type="regional_organisation",
    description=(
        "Regional organisation connecting six Gulf Arab states."
    ),
    members=(
        "Saudi Arabia",
        "United Arab Emirates",
        "Other GCC states",
    ),
    headquarters="Riyadh",
    strategic_themes=(
        "Gulf",
        "energy",
        "Iran",
        "regional security",
        "trade",
    ),
    aliases=(
        "Gulf Cooperation Council",
        "GCC",
    ),
)

USMCA = Organisation(
    identifier="USMCA",
    name="USMCA",
    organisation_type="trade_agreement",
    description=(
        "North American trade agreement linking the United States, "
        "Mexico and Canada."
    ),
    members=(
        "United States",
        "Mexico",
        "Canada",
    ),
    strategic_themes=(
        "North American trade",
        "manufacturing",
        "nearshoring",
        "supply chains",
        "US-Mexico relations",
    ),
    aliases=(
        "United States-Mexico-Canada Agreement",
        "USMCA",
        "T-MEC",
        "CUSMA",
    ),
)


# ---------------------------------------------------------------------------
# Organisation catalogue
# ---------------------------------------------------------------------------

ALL_ORGANISATIONS = (
    EU,
    NATO,
    BRICS,
    G7,
    G20,
    UN,
    WTO,
    OECD,
    ASEAN,
    SCO,
    GCC,
    USMCA,
)

ORGANISATION_MAP = {
    organisation.identifier: organisation
    for organisation in ALL_ORGANISATIONS
}


# ---------------------------------------------------------------------------
# Country catalogue
# ---------------------------------------------------------------------------

ALL_COUNTRIES = (
    MEXICO,
    UNITED_STATES,
    CANADA,
    BRAZIL,
    UNITED_KINGDOM,
    FRANCE,
    GERMANY,
    SPAIN,
    ITALY,
    POLAND,
    UKRAINE,
    RUSSIA,
    CHINA,
    JAPAN,
    INDIA,
    SOUTH_KOREA,
    NORTH_KOREA,
    TAIWAN,
    INDONESIA,
    ISRAEL,
    IRAN,
    SAUDI_ARABIA,
    UNITED_ARAB_EMIRATES,
)

COUNTRY_MAP = {
    country.code: country
    for country in ALL_COUNTRIES
}

COUNTRY_NAME_MAP = {
    country.name.lower(): country
    for country in ALL_COUNTRIES
}


# ---------------------------------------------------------------------------
# Regions
# ---------------------------------------------------------------------------

REGION_MEXICO = Region(
    identifier="mexico",
    name="Mexico",
    countries=("Mexico",),
    newsletter_priority=PRIORITY_PRIMARY,
    strategic_themes=(
        "US-Mexico relations",
        "trade",
        "migration",
        "security",
        "energy",
        "nearshoring",
    ),
)

REGION_USA = Region(
    identifier="usa",
    name="United States",
    countries=("United States",),
    newsletter_priority=PRIORITY_PRIMARY,
    strategic_themes=(
        "foreign policy",
        "trade",
        "China",
        "Europe",
        "Middle East",
        "NATO",
    ),
)

REGION_EUROPE = Region(
    identifier="europe",
    name="Europe",
    countries=(
        "United Kingdom",
        "France",
        "Germany",
        "Spain",
        "Italy",
        "Poland",
        "Ukraine",
        "Russia",
    ),
    newsletter_priority=PRIORITY_PRIMARY,
    strategic_themes=(
        "EU",
        "NATO",
        "Russia",
        "Ukraine",
        "European economy",
        "energy",
        "defence",
    ),
)

REGION_ASIA = Region(
    identifier="asia",
    name="Asia",
    countries=(
        "China",
        "Japan",
        "India",
        "South Korea",
        "North Korea",
        "Taiwan",
        "Indonesia",
    ),
    newsletter_priority=PRIORITY_PRIMARY,
    strategic_themes=(
        "US-China relations",
        "Indo-Pacific",
        "Taiwan",
        "trade",
        "technology",
        "South China Sea",
    ),
)

REGION_MIDDLE_EAST = Region(
    identifier="middle_east",
    name="Middle East",
    countries=(
        "Israel",
        "Iran",
        "Saudi Arabia",
        "United Arab Emirates",
    ),
    newsletter_priority=PRIORITY_HIGH,
    strategic_themes=(
        "Israel",
        "Iran",
        "Gulf",
        "energy",
        "United States",
        "security",
    ),
)

REGION_LATIN_AMERICA = Region(
    identifier="latin_america",
    name="Latin America",
    countries=(
        "Mexico",
        "Brazil",
    ),
    newsletter_priority=PRIORITY_NORMAL,
    strategic_themes=(
        "trade",
        "China",
        "United States",
        "energy",
        "BRICS",
    ),
)

ALL_REGIONS = (
    REGION_MEXICO,
    REGION_USA,
    REGION_EUROPE,
    REGION_ASIA,
    REGION_MIDDLE_EAST,
    REGION_LATIN_AMERICA,
)

REGION_MAP = {
    region.identifier: region
    for region in ALL_REGIONS
}


# ---------------------------------------------------------------------------
# Geopolitical relationships
# ---------------------------------------------------------------------------

US_MEXICO = Relationship(
    first_party="United States",
    second_party="Mexico",
    relationship_type="strategic_and_economic_partnership",
    description=(
        "A deeply integrated bilateral relationship centred on trade, "
        "migration, border security, energy and North American supply chains."
    ),
    strategic_themes=(
        "USMCA",
        "trade",
        "migration",
        "border security",
        "nearshoring",
        "energy",
    ),
)

US_CHINA = Relationship(
    first_party="United States",
    second_party="China",
    relationship_type="strategic_competition",
    description=(
        "A major global relationship characterised by economic "
        "interdependence alongside strategic, technological and security "
        "competition."
    ),
    strategic_themes=(
        "trade",
        "tariffs",
        "technology",
        "Taiwan",
        "semiconductors",
        "Indo-Pacific",
    ),
)

US_RUSSIA = Relationship(
    first_party="United States",
    second_party="Russia",
    relationship_type="strategic_rivalry",
    description=(
        "A major security relationship shaped by Russia's relations with "
        "Europe and the war in Ukraine."
    ),
    strategic_themes=(
        "Ukraine",
        "NATO",
        "sanctions",
        "arms control",
        "energy",
    ),
)

CHINA_RUSSIA = Relationship(
    first_party="China",
    second_party="Russia",
    relationship_type="strategic_partnership",
    description=(
        "A relationship involving extensive diplomatic, economic and "
        "strategic cooperation, while remaining shaped by each country's "
        "independent interests."
    ),
    strategic_themes=(
        "energy",
        "trade",
        "BRICS",
        "Central Asia",
        "global governance",
    ),
)

CHINA_EU = Relationship(
    first_party="China",
    second_party="European Union",
    relationship_type="economic_and_strategic_relationship",
    description=(
        "A major economic relationship increasingly shaped by questions "
        "of trade, industrial policy, technology and strategic dependence."
    ),
    strategic_themes=(
        "trade",
        "technology",
        "electric vehicles",
        "supply chains",
        "strategic autonomy",
    ),
)

EU_US = Relationship(
    first_party="European Union",
    second_party="United States",
    relationship_type="transatlantic_partnership",
    description=(
        "A central economic and security relationship linking European "
        "and North American institutions."
    ),
    strategic_themes=(
        "NATO",
        "trade",
        "defence",
        "Ukraine",
        "technology",
    ),
)

EU_RUSSIA = Relationship(
    first_party="European Union",
    second_party="Russia",
    relationship_type="strategic_rivalry",
    description=(
        "A relationship heavily shaped by European security concerns, "
        "Ukraine, sanctions and energy."
    ),
    strategic_themes=(
        "Ukraine",
        "sanctions",
        "energy",
        "European security",
    ),
)

CHINA_TAIWAN = Relationship(
    first_party="China",
    second_party="Taiwan",
    relationship_type="cross_strait_strategic_tension",
    description=(
        "A highly sensitive relationship with major implications for "
        "regional security, semiconductor supply chains and US-China "
        "relations."
    ),
    strategic_themes=(
        "Taiwan Strait",
        "semiconductors",
        "US-China relations",
        "Indo-Pacific",
    ),
)

ISRAEL_IRAN = Relationship(
    first_party="Israel",
    second_party="Iran",
    relationship_type="strategic_rivalry",
    description=(
        "A major Middle Eastern security relationship involving competing "
        "regional interests, military capabilities and nuclear concerns."
    ),
    strategic_themes=(
        "nuclear programme",
        "Middle East",
        "regional security",
        "United States",
        "energy",
    ),
)

INDIA_CHINA = Relationship(
    first_party="India",
    second_party="China",
    relationship_type="strategic_competition",
    description=(
        "A major Asian relationship involving territorial, economic and "
        "strategic competition alongside significant bilateral trade."
    ),
    strategic_themes=(
        "border",
        "trade",
        "Indo-Pacific",
        "BRICS",
        "technology",
    ),
)

ALL_RELATIONSHIPS = (
    US_MEXICO,
    US_CHINA,
    US_RUSSIA,
    CHINA_RUSSIA,
    CHINA_EU,
    EU_US,
    EU_RUSSIA,
    CHINA_TAIWAN,
    ISRAEL_IRAN,
    INDIA_CHINA,
)


# ---------------------------------------------------------------------------
# Lookup functions
# ---------------------------------------------------------------------------

def get_country(
    identifier: str,
) -> Country | None:
    """
    Retrieve a country by ISO-like code or name.
    """

    if not identifier:
        return None

    identifier = identifier.strip()

    country = COUNTRY_MAP.get(
        identifier.upper()
    )

    if country:

        return country

    return COUNTRY_NAME_MAP.get(
        identifier.lower()
    )


def get_organisation(
    identifier: str,
) -> Organisation | None:
    """
    Retrieve an organisation by identifier or common alias.
    """

    if not identifier:
        return None

    identifier = identifier.strip()

    organisation = ORGANISATION_MAP.get(
        identifier.upper()
    )

    if organisation:

        return organisation

    lowered = identifier.lower()

    for organisation in ALL_ORGANISATIONS:

        if lowered == organisation.name.lower():

            return organisation

        if any(
            lowered == alias.lower()
            for alias
            in organisation.aliases
        ):

            return organisation

    return None


def get_region(
    identifier: str,
) -> Region | None:
    """
    Retrieve a region by identifier or name.
    """

    if not identifier:
        return None

    identifier = identifier.strip()

    region = REGION_MAP.get(
        identifier.lower()
    )

    if region:

        return region

    for region in ALL_REGIONS:

        if (
            region.name.lower()
            == identifier.lower()
        ):

            return region

    return None


# ---------------------------------------------------------------------------
# Relationship lookup
# ---------------------------------------------------------------------------

def find_relationships(
    party: str,
) -> list[Relationship]:
    """
    Find reference relationships involving a country or organisation.
    """

    party_lower = party.lower().strip()

    return [
        relationship
        for relationship
        in ALL_RELATIONSHIPS
        if (
            relationship.first_party.lower()
            == party_lower
            or relationship.second_party.lower()
            == party_lower
        )
    ]


def get_relationship(
    first_party: str,
    second_party: str,
) -> Relationship | None:
    """
    Find a relationship regardless of party ordering.
    """

    first = first_party.lower().strip()

    second = second_party.lower().strip()

    for relationship in ALL_RELATIONSHIPS:

        a = relationship.first_party.lower()

        b = relationship.second_party.lower()

        if (
            a == first
            and b == second
        ):

            return relationship

        if (
            a == second
            and b == first
        ):

            return relationship

    return None


# ---------------------------------------------------------------------------
# Newsletter-focused context
# ---------------------------------------------------------------------------

PRIMARY_NEWSLETTER_AREAS = (
    "Mexico",
    "United States",
    "Europe",
    "Asia",
)


SECONDARY_NEWSLETTER_AREAS = (
    "Middle East",
    "Latin America",
)


def get_primary_newsletter_countries() -> list[Country]:
    """
    Return countries with explicit primary newsletter relevance.
    """

    return [
        country
        for country in ALL_COUNTRIES
        if country.newsletter_priority
        == PRIORITY_PRIMARY
    ]


def get_newsletter_context(
    region: str | None = None,
) -> dict[str, Any]:
    """
    Build structured geopolitical context for the AI.

    This is reference context only. It should be combined with current
    research before generating analysis.
    """

    selected_countries = list(
        ALL_COUNTRIES
    )

    selected_regions = list(
        ALL_REGIONS
    )

    if region:

        region_obj = get_region(
            region
        )

        if region_obj:

            country_names = {
                name.lower()
                for name
                in region_obj.countries
            }

            selected_countries = [
                country
                for country
                in ALL_COUNTRIES
                if country.name.lower()
                in country_names
            ]

            selected_regions = [
                region_obj
            ]

    return {
        "countries": [
            {
                "code": country.code,
                "name": country.name,
                "region": country.region,
                "subregion": country.subregion,
                "priority": country.newsletter_priority,
                "themes": list(
                    country.strategic_themes
                ),
            }
            for country
            in selected_countries
        ],
        "regions": [
            {
                "identifier": item.identifier,
                "name": item.name,
                "countries": list(
                    item.countries
                ),
                "themes": list(
                    item.strategic_themes
                ),
            }
            for item
            in selected_regions
        ],
        "organisations": [
            {
                "identifier": organisation.identifier,
                "name": organisation.name,
                "type": organisation.organisation_type,
                "themes": list(
                    organisation.strategic_themes
                ),
            }
            for organisation
            in ALL_ORGANISATIONS
        ],
        "relationships": [
            {
                "first_party": relationship.first_party,
                "second_party": relationship.second_party,
                "type": relationship.relationship_type,
                "themes": list(
                    relationship.strategic_themes
                ),
            }
            for relationship
            in ALL_RELATIONSHIPS
        ],
    }


# ---------------------------------------------------------------------------
# Entity extraction helpers
# ---------------------------------------------------------------------------

def find_entities_in_text(
    text: str,
) -> dict[str, list[str]]:
    """
    Find known countries and organisations mentioned in a piece of text.

    This is intentionally a lightweight dictionary-based detector. It is
    not intended to replace an NLP entity-recognition system.
    """

    if not text:

        return {
            "countries": [],
            "organisations": [],
        }

    lowered = text.lower()

    countries: list[str] = []

    for country in ALL_COUNTRIES:

        candidates = (
            country.name,
        ) + country.aliases

        if any(
            candidate.lower()
            in lowered
            for candidate
            in candidates
        ):

            countries.append(
                country.name
            )

    organisations: list[str] = []

    for organisation in ALL_ORGANISATIONS:

        candidates = (
            organisation.name,
        ) + organisation.aliases

        if any(
            candidate.lower()
            in lowered
            for candidate
            in candidates
        ):

            organisations.append(
                organisation.name
            )

    return {
        "countries": sorted(
            set(countries)
        ),
        "organisations": sorted(
            set(organisations)
        ),
    }


# ---------------------------------------------------------------------------
# Strategic-theme extraction
# ---------------------------------------------------------------------------

def find_themes_in_text(
    text: str,
) -> list[str]:
    """
    Identify broad strategic themes based on the reference catalogue.
    """

    if not text:

        return []

    lowered = text.lower()

    themes: set[str] = set()

    for country in ALL_COUNTRIES:

        for theme in country.strategic_themes:

            if theme.lower() in lowered:

                themes.add(
                    theme
                )

    for organisation in ALL_ORGANISATIONS:

        for theme in organisation.strategic_themes:

            if theme.lower() in lowered:

                themes.add(
                    theme
                )

    for relationship in ALL_RELATIONSHIPS:

        for theme in relationship.strategic_themes:

            if theme.lower() in lowered:

                themes.add(
                    theme
                )

    return sorted(
        themes
    )


# ---------------------------------------------------------------------------
# AI prompt context
# ---------------------------------------------------------------------------

def country_to_prompt_context(
    country: Country,
) -> str:
    """
    Convert country reference information into AI-readable context.
    """

    return "\n".join(
        [
            f"Country: {country.name}",
            f"Region: {country.region}",
            f"Subregion: {country.subregion}",
            (
                "Strategic themes: "
                + ", ".join(
                    country.strategic_themes
                )
            ),
            (
                "Relevant organisations: "
                + ", ".join(
                    country.organisations
                )
            ),
        ]
    )


def relationship_to_prompt_context(
    relationship: Relationship,
) -> str:
    """
    Convert a relationship into AI-readable context.
    """

    return "\n".join(
        [
            (
                "Relationship: "
                f"{relationship.first_party} — "
                f"{relationship.second_party}"
            ),
            (
                "Type: "
                f"{relationship.relationship_type}"
            ),
            (
                "Context: "
                f"{relationship.description}"
            ),
            (
                "Themes: "
                + ", ".join(
                    relationship.strategic_themes
                )
            ),
        ]
    )


def build_geopolitical_prompt_context(
    countries: list[str] | None = None,
    relationships: list[
        tuple[str, str]
    ] | None = None,
) -> str:
    """
    Build a concise geopolitical reference block for the AI.
    """

    sections: list[str] = []

    if countries:

        selected = [
            get_country(
                country
            )
            for country
            in countries
        ]

        selected = [
            country
            for country
            in selected
            if country is not None
        ]

        if selected:

            sections.append(
                "COUNTRY CONTEXT"
            )

            sections.extend(
                country_to_prompt_context(
                    country
                )
                for country
                in selected
            )

    if relationships:

        selected_relationships = []

        for first, second in relationships:

            relationship = get_relationship(
                first,
                second,
            )

            if relationship:

                selected_relationships.append(
                    relationship
                )

        if selected_relationships:

            sections.append(
                "RELATIONSHIP CONTEXT"
            )

            sections.extend(
                relationship_to_prompt_context(
                    relationship
                )
                for relationship
                in selected_relationships
            )

    return "\n\n".join(
        sections
    )
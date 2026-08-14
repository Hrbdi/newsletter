```python
"""
News source configuration for The Strategic Review.

Sources are organised by:
- category: broad editorial category
- region: geographical relevance
- priority: importance/reliability for the newsletter
- url: RSS/Atom feed URL

The collector treats feeds as discovery sources. Important stories
should ultimately be cross-checked against multiple reputable outlets
before being presented as established fact.
"""

from __future__ import annotations


NEWS_SOURCES = [

    # ------------------------------------------------------------------
    # GLOBAL / GENERAL NEWS
    # ------------------------------------------------------------------

    {
        "name": "BBC World",
        "category": "global",
        "region": "global",
        "priority": 5,
        "url": "https://feeds.bbci.co.uk/news/world/rss.xml",
    },

    {
        "name": "The Guardian World",
        "category": "global",
        "region": "global",
        "priority": 4,
        "url": "https://www.theguardian.com/world/rss",
    },

    {
        "name": "Al Jazeera",
        "category": "global",
        "region": "global",
        "priority": 4,
        "url": "https://www.aljazeera.com/xml/rss/all.xml",
    },


    # ------------------------------------------------------------------
    # UNITED STATES
    # ------------------------------------------------------------------

    {
        "name": "The Guardian US",
        "category": "politics",
        "region": "United States",
        "priority": 4,
        "url": "https://www.theguardian.com/us-news/rss",
    },

    {
        "name": "NPR World",
        "category": "global",
        "region": "United States",
        "priority": 3,
        "url": "https://feeds.npr.org/1004/rss.xml",
    },


    # ------------------------------------------------------------------
    # EUROPE
    # ------------------------------------------------------------------

    {
        "name": "Politico Europe",
        "category": "europe",
        "region": "Europe",
        "priority": 5,
        "url": "https://www.politico.eu/feed/",
    },

    {
        "name": "Euractiv",
        "category": "europe",
        "region": "Europe",
        "priority": 4,
        "url": "https://www.euractiv.com/feed/",
    },

    {
        "name": "The Guardian Europe",
        "category": "europe",
        "region": "Europe",
        "priority": 4,
        "url": "https://www.theguardian.com/world/europe-news/rss",
    },


    # ------------------------------------------------------------------
    # ASIA
    # ------------------------------------------------------------------

    {
        "name": "The Guardian Asia",
        "category": "asia",
        "region": "Asia",
        "priority": 4,
        "url": "https://www.theguardian.com/world/asia/rss",
    },

    {
        "name": "Nikkei Asia",
        "category": "asia",
        "region": "Asia",
        "priority": 5,
        "url": "https://asia.nikkei.com/rss/feed/nar",
    },


    # ------------------------------------------------------------------
    # ECONOMICS / BUSINESS
    # ------------------------------------------------------------------

    {
        "name": "The Guardian Business",
        "category": "economics",
        "region": "global",
        "priority": 4,
        "url": "https://www.theguardian.com/business/rss",
    },

    {
        "name": "BBC Business",
        "category": "economics",
        "region": "global",
        "priority": 4,
        "url": "https://feeds.bbci.co.uk/news/business/rss.xml",
    },


    # ------------------------------------------------------------------
    # INTERNATIONAL RELATIONS / ANALYSIS
    # ------------------------------------------------------------------

    {
        "name": "Foreign Affairs",
        "category": "analysis",
        "region": "global",
        "priority": 5,
        "url": "https://www.foreignaffairs.com/rss.xml",
    },

    {
        "name": "Council on Foreign Relations",
        "category": "analysis",
        "region": "global",
        "priority": 5,
        "url": "https://www.cfr.org/rss",
    },

    {
        "name": "Chatham House",
        "category": "analysis",
        "region": "global",
        "priority": 5,
        "url": "https://www.chathamhouse.org/rss.xml",
    },


    # ------------------------------------------------------------------
    # MEXICO
    # ------------------------------------------------------------------

    {
        "name": "El Universal",
        "category": "politics",
        "region": "Mexico",
        "priority": 4,
        "url": "https://www.eluniversal.com.mx/rss.xml",
    },

    {
        "name": "Mexico News Daily",
        "category": "mexico",
        "region": "Mexico",
        "priority": 3,
        "url": "https://mexiconewsdaily.com/feed/",
    },

]


def get_sources() -> list[dict]:
    """
    Return the configured news sources.

    Keeping this behind a function makes it easier to modify or filter
    the source list later.
    """

    return NEWS_SOURCES.copy()
```

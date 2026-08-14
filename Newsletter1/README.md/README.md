# The Strategic Review

> A weekly geopolitical, economic and diplomatic briefing, automatically researched, written and delivered by email.

---

## Overview

**The Strategic Review** is an automated weekly newsletter focused on the developments that matter most in international affairs.

It is designed to provide a substantial weekly briefing that can be read during a commute rather than functioning as a short daily news digest.

The newsletter focuses on:

- 🌎 Geopolitics
- 💰 Economics
- 🤝 Diplomacy
- 🏛️ International organisations and blocs
- 🇲🇽 Mexico
- 🇺🇸 United States
- 🇪🇺 Europe
- 🌏 Asia
- 🌐 Other countries and regions relevant to the week's developments

Each edition also contains:

- A featured **Deep Dive**
- **Things to Watch Next Week**
- Relevant charts and data visualisations
- Important upcoming international events
- Relevant events near the reader
- Sources for the reporting and analysis used

---

# How it works

The project is designed around an automated weekly pipeline:

```text
                ┌──────────────────────┐
                │   Weekly GitHub Job   │
                └──────────┬───────────┘
                           │
                           ▼
                ┌──────────────────────┐
                │    News Research      │
                └──────────┬───────────┘
                           │
                           ▼
                ┌──────────────────────┐
                │ Clean & Deduplicate   │
                └──────────┬───────────┘
                           │
                           ▼
                ┌──────────────────────┐
                │   AI Analysis        │
                └──────────┬───────────┘
                           │
             ┌─────────────┼─────────────┐
             ▼             ▼             ▼
       Main Sections   Deep Dive   Watch Next Week
             │             │             │
             └─────────────┼─────────────┘
                           ▼
                ┌──────────────────────┐
                │  Calendar & Events    │
                └──────────┬───────────┘
                           │
                           ▼
                ┌──────────────────────┐
                │ Charts & Data         │
                └──────────┬───────────┘
                           │
                           ▼
                ┌──────────────────────┐
                │ Newsletter Rendering  │
                └──────────┬───────────┘
                           │
                           ▼
                ┌──────────────────────┐
                │    Gmail Delivery    │
                └──────────────────────┘
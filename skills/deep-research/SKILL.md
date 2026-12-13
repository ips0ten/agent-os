---
name: deep-research
description: Use when researching topics, entities, sentiment, places, or videos across multiple platforms (Web, YouTube, Reddit, X, Facebook, Instagram, Google Maps) instead of relying on web search alone.
---

# Deep Multi-Platform Research

> **Host tool mapping:** In OpenCode, use `websearch` for `web_search` and the `browser` tool (for example `browser.tabs.open`) for `openbot_browser`. The workflow and source rules below stay the same.

Read `references/platforms.md` for platform-specific extraction tactics before querying a target platform.

## 1. Search & Platform Routing
- **Discover first:** Run targeted `web_search` queries (`site:reddit.com`, `site:x.com`, `site:youtube.com`, `site:facebook.com`, `site:instagram.com`, exact quotes) to map threads, handles, and places.
- **Public structured data first:** Prefer `yt-dlp` (YouTube metadata/subtitles) and Reddit `.json` endpoints before launching browser tabs.
- **JS & interactive platforms:** Use `openbot_browser` (`open`, `navigate`, `run_script`, `snapshot`, `scroll`) for Google Maps, X, Facebook, and Instagram, reusing the persistent shared browser session; close temporary tabs when done.

## 2. Access & Safety Gates
- **Never bypass anti-bot or auth gates:** Do not evade CAPTCHAs, rate limits, or login walls.
- **Signed-out blocks:** If a platform requires login or CAPTCHA, call `request_takeover` when user-facing, or stop that source and report `LOGIN_REQUIRED` / `BLOCKED` to `Orchestrator`.
- **Read-only discipline:** Never post, like, comment, follow, or modify account state during research.

## 3. Triangulation & Output Contract
- Verify key facts, reviews, or metrics across **>= 2 independent sources** when available.
- Cite every claim with: **platform**, **exact URL**, **author/channel/place**, and **date/metric observed**.
- Separate verified observations (`VERIFIED`) from single-source or gated gaps (`UNVERIFIED` / `LOGIN_REQUIRED`).

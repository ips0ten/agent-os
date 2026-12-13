# Platform Extraction Tactics (Read-Only)

> OpenCode: replace `web_search` with `websearch` and `openbot_browser` with the `browser` tool.

Use the lightest reliable source first; escalate to `openbot_browser` only when structured endpoints or `web_search` cannot reach dynamic content.

## YouTube (`yt-dlp` + `web_search`)
- **Metadata & chapters:**
  `yt-dlp --dump-single-json --skip-download "<url_or_ytsearch5:query>"`
- **Subtitles / transcripts (read content, not just titles):**
  `yt-dlp --write-auto-subs --write-subs --sub-langs "ar,en" --sub-format vtt --skip-download -o "/tmp/yt_%(id)s" "<url>"`
  Extract clean text from the `.vtt` file and delete temp files in `/tmp` afterwards. Use `read_video` only when visual frames are required.

## Reddit (`curl` JSON + `web_search`)
- **Discovery:** `web_search` with `site:reddit.com <topic>` or `site:reddit.com/r/<subreddit>`.
- **Full post & comments:** Fetch `<thread_url>.json` (or `https://www.reddit.com/search.json?q=<encoded>&sort=relevance&limit=10`) with a descriptive `User-Agent` header (`curl -sA "AgentOS-Scout/1.0"`). Parse title, score, and top comment threads with `jq` or `python3`. If blocked (`403`/`429`), fall back to `openbot_browser`.

## Google Maps (`openbot_browser` + `web_search`)
- Open `https://www.google.com/maps/search/<url_encoded_query>` in `openbot_browser`.
- Capture place name, rating, total reviews, category, address, opening hours, phone, website, and sort/scroll reviews via `run_script` + `snapshot`.
- Cross-check official website and external reviews via `web_search`.

## X / Twitter (`web_search` + `openbot_browser`)
- Map relevant posts/accounts via `web_search` (`site:x.com <query>`).
- Open specific posts or profiles in `openbot_browser` to read thread replies, timestamps, and linked primary sources. If an auth wall blocks reading, report `LOGIN_REQUIRED` (or `request_takeover` if interacting directly with the user).

## Facebook & Instagram (`web_search` + `openbot_browser`)
- Discover public pages, posts, and reels via `web_search` (`site:facebook.com`, `site:instagram.com`).
- Inspect public content in `openbot_browser` (reusing OpenBot's persistent shared browser profile if already signed in).
- **Strict boundary:** Never scrape credentials or bypass login checkpoints; on login wall or CAPTCHA, stop that source and report `LOGIN_REQUIRED` (or `request_takeover`).

## GitHub, TikTok & Other Platforms
- **GitHub:** Prefer `gh` CLI (`gh search repos`, `gh search issues`, `gh api`) for exact code, issues, and release history.
- **TikTok / LinkedIn / Niche Forums:** Combine `web_search` (`site:`), `yt-dlp --dump-single-json` (for public TikTok metadata), and `openbot_browser` while obeying all auth/CAPTCHA stop rules.

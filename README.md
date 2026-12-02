# ContentAI: Autonomous Multi-Account Social Media Manager & AI Video Creation Studio

A production-grade, standalone Python project for **autonomous multi-account social media management** and **high-retention video creation** across Instagram Reels, TikTok, YouTube Shorts, X/Twitter, and LinkedIn.

Decoupled from OpenGen as an independent project, ContentAI operates as a complete CLI tool, background automation engine, and FastAPI server.

---

## Key Capabilities

1. **Multi-Account Social Media Management (`content_ai.accounts`):**
   - Store and manage credentials for unlimited accounts across Instagram, TikTok, YouTube Shorts, X/Twitter, and LinkedIn.
   - Encrypted at rest via Fernet AES-128-CBC encryption.
   - Per-account rate-limit tracking, health checking, token refreshing, and active profile switching.
   - Support for both Direct API/Session clients (Instagrapi, YouTube v3, TikTok) and unified open-source bridges (Postiz).

2. **Autonomous Multi-Format Video Creation (`content_ai.creation`):**
   - **Human Creator & Educational Reels (The Master Template):** Centered speaker, upper yellow title hooks, word-by-word kinetic captions with yellow rounded pill highlights, 4-phase educational overlays (green safe box, red danger zones, dashed guidelines, yellow highlight band), and speech-motivated punch-ins.
   - **Code & Developer Velocity Reels:** Monospace syntax diffs, terminal typing animations, glowing cyan badge hooks.
   - **Metric & Finance Explainers:** Accelerating rolling odometer KPI counters, growth curves, and callout annotations.
   - **SaaS Feature Blitz:** Smooth screen pan-and-scan, isometric popouts, cursor click ripples.
   - **Documentary Collage & B-Roll:** Multi-layer collage, paper-tear masks, Ken Burns archival zooms.
   - **Split-Screen Versus / Reaction:** 50/50 vertical or top-bottom split screen with animated dividing hairline.
   - **Tweet Aura:** 3-tier viral Twitter/X glassmorphism card with verified badges.

3. **Human-in-the-Loop Review Gate (`content_ai.review`):**
   - Every generated reel is staged in `storage/staged/` with an interactive manifest `batch_manifest.json`.
   - Explicit CLI review commands: `content-ai review list`, `content-ai review approve <id>`, `content-ai review reject <id>`.
   - Strict publishing invariant: **zero posts are published without explicit approval**.

4. **Tier G6 Quality Gauntlet (`content_ai.intelligence.gauntlet`):**
   - 12 pre-flight verification checks: safe-zone margins, facial occlusion avoidance, subtitle drift $\le 33\text{ms}$, corner radius $\ge 24\text{px}$, overlay transparency $0.18 - 0.28$, and 0 black bars.

---

## Project Structure

```
social-media/content-ai/
├── config.py                     # Central configuration & safe zones
├── cli.py                        # Typer CLI application
├── app.py                        # FastAPI REST API server
├── pyproject.toml                # Project packaging
├── requirements.txt              # Pinned dependencies
├── content_ai/
│   ├── accounts/                 # Multi-account storage, encryption, health
│   ├── creation/                 # 7 video formats, pills, captions, overlays, scrubber
│   ├── publishing/               # Instagram, TikTok, YouTube, Postiz publishers & scheduler
│   ├── review/                   # Staging, batch manifest, review gate
│   ├── intelligence/             # G6 Gauntlet, 13 formats narrative engine, effort map
│   └── audio/                    # Forced alignment, EBU R128 (-14 LUFS) DSP
├── storage/
│   ├── accounts/                 # Encrypted account database
│   ├── content/                  # Raw footage & screen recordings
│   ├── music/                    # Audio tracks & Foley SFX
│   ├── staged/                   # Rendered MP4s awaiting review
│   └── published/                # Published media archive & logs
└── tests/                        # Full unit & integration test suite
```

---

## Quickstart & CLI Commands

### 1. Installation
```bash
cd social-media/content-ai
pip install -r requirements.txt
```

### 2. Manage Social Accounts
```bash
# Add a new Instagram account
content-ai account add --platform instagram --handle @tech_creator --name "Tech Creator" --username "my_user" --password "my_pass"

# List configured accounts
content-ai account list

# Check token / login health
content-ai account check --handle @tech_creator
```

### 3. Generate Videos
```bash
# Generate single educational talking-head reel with kinetic captions & safe-zone overlays
content-ai video create --format human_educational --input ./storage/content/speaker.mp4 --title "SAFE ZONE SECRET"

# Auto-classify input and render optimal format
content-ai video create --input ./storage/content/demo.mp4

# Batch generate 10 reels from content/ and music/
content-ai video batch --count 10 --format human_educational
```

### 4. Review & Publish
```bash
# View staged reels pending review
content-ai review list

# Approve reels
content-ai review approve reel_01 reel_02
content-ai review approve --all

# Publish approved reels to active social accounts
content-ai publish --approved
```

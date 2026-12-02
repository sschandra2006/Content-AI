# ContentAI Roadmap (GSD Phases)

## Phase 1: Foundation & Core Video Studio [COMPLETE]
- [x] Multi-account encrypted storage (`content_ai.accounts`)
- [x] 7 vertical short-form video generation formats (`content_ai.creation`)
- [x] Kinetic captions and rounded highlight pills (`content_ai.creation.captions`, `content_ai.creation.pills`)
- [x] EBU R128 (-14 LUFS) audio DSP (`content_ai.audio.dsp`)
- [x] Staged review gate & batch manifest (`content_ai.review.gate`)
- [x] Typer CLI & FastAPI server (`cli.py`, `app.py`)

## Phase 2: Creative & Motion Intelligence [COMPLETE]
- [x] One-take jumpcut engine (`content_ai.creative.onetake_cutter`)
- [x] Documentary collage & B-roll (`content_ai.creative.collage_broll`)
- [x] Timeline export to FCPXML/OTIO (`content_ai.creative.timeline_export`)
- [x] 12-rule G6 Quality Gauntlet (`content_ai.intelligence.gauntlet`)
- [x] Sound designer & film stylist (`content_ai.motion`)
- [x] Social image engine & carousel builder (`content_ai.images`, `content_ai.carousel`)

## Phase 3: Token Optimization, Ponytail & Graphify [IN PROGRESS]
- [x] Establish Ponytail rules (`AGENTS.md`, `.agent/rules/ponytail.md`, `.gemini/rules/ponytail.md`)
- [x] GSD configuration & planning architecture (`.planning/`)
- [x] Implement deterministic AST Graphify engine (`content_ai/intelligence/graphify.py`)
- [x] Generate comprehensive repository Knowledge Graph (`.planning/graphs/`)
- [x] Add CLI commands (`content-ai graphify build`, `query`, `status`, `audit`)
- [x] Audit codebase for Ponytail compliance and eliminate token bloat
- [x] Ensure 100% test coverage and validation across all modules

## Phase 4: Ecosystem Upgrades & Production Automation [COMPLETE]
- [x] False-start & bad-take scrubber (`content_ai.creative.retake_scrubber` — Ghost Editor / Herk Edit Kit)
- [x] Spring physics & kinetic punch-ins (`content_ai.motion.spring_physics` — Motion-Design-Skill / Anime.js)
- [x] Hand-drawn line art doodle overlays (`content_ai.creation.line_art` — Line Art Animation / Editorial Motion Graphics)
- [x] Automated yt-dlp media ingestion (`content_ai.creation.ingestion` — yt-dlp / Open Montage)
- [x] Viral hook scorer & algorithmic SEO generator (`content_ai.intelligence.hook_scorer` — Instagram Agent Skills / Claude SEO)
- [x] CLI commands (`ingest audio/video`, `hook score/seo`, `video scrub-retakes`) and FastAPI endpoints
- [x] 90/90 passing unit and integration tests

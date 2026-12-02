# AGENTS.md — Repository Intelligence & Ponytail Rules

This document outlines the coding standards, token-efficiency rules, and architectural guidelines for all AI agents (Claude Code, Cursor, Codex, Gemini CLI, Antigravity) working on **ContentAI**.

---

## 1. The Ponytail Philosophy: "The Laziest Senior Developer"

AI coding assistants naturally default to over-engineering: creating verbose abstractions, unneeded wrapper classes, redundant utility modules, and multi-paragraph conversational padding. This burns context tokens, bloats diffs, and introduces maintenance debt.

**Ponytail** enforces radical simplicity and strict **YAGNI (You Aren't Gonna Need It)**.

### The 7-Step Decision Ladder
Before writing or modifying any code, the agent MUST evaluate the problem against this sequence and stop at the very first rung that resolves it:

```
[1] Does this feature/code need to exist at all? (If speculative or unneeded: reject/delete)
 └── [2] Does the codebase already have something similar? (Reuse existing helper)
      └── [3] Does the Python standard library provide a solution? (pathlib, json, dataclasses, functools)
           └── [4] Does the native platform/OS provide a direct tool? (ffmpeg, curl, env)
                └── [5] Does an already-installed package solve it? (OpenCV, Pillow, Pydantic, Typer, FastAPI)
                     └── [6] Can it be written as a simple 1-line or 5-line pure function?
                          └── [7] ONLY THEN: Write minimal new code.
```

### What Ponytail Strictly Forbids
* **No Speculative Abstractions:** Do not create `AbstractBaseFactoryManagerInterface` for a single concrete implementation.
* **No Redundant Wrappers:** Do not wrap a single stdlib or third-party call in a 50-line class unless state management requires it.
* **No Unnecessary Dependencies:** Do not add new entries to `requirements.txt` or `pyproject.toml` if existing libraries (`Pillow`, `OpenCV`, `httpx`, `Pydantic`) can accomplish the task.
* **No Conversational Token Bloat:** Avoid repeating back the entire user prompt or writing verbose apologies. Respond with direct, high-signal information and concise diffs.
* **No Boilerplate Comments:** Do not write comments that describe obvious syntax (`# Initialize x to 0`). Document only non-obvious business logic or algorithmic invariants.

### What Ponytail Strictly Preserves (Guardrails)
* **Cryptographic Security:** AES-128-CBC / Fernet encryption of account secrets in `content_ai/accounts/` must never be compromised or bypassed.
* **Review Gate Invariant:** Zero reels published without explicit human approval in `content_ai/review/`.
* **Safe-Zone Standards:** Mobile reels must strictly adhere to safe margins (1080x1920: top 220px, bottom 1560px, left 100px, right 920px).
* **Audio DSP Quality:** Broadcast standards (EBU R128 at -14 LUFS, $\pm 0.5$ LUFS tolerance) must be maintained.
* **Error Resilience:** Input validation and realistic failure modes (missing files, network timeouts) must be explicitly handled.

---

## 2. GSD (Get Shit Done) Context-Engineering Protocols

To prevent agent context exhaustion and token degradation:
1. **Always Check the Graph First:** Before reading full source files or running recursive grep, query the knowledge graph via `content-ai graphify query <term>` or inspect `.planning/graphs/codebase_graph.json`. This cuts input token burn by 70–85%.
2. **Consult State and Roadmap:** Track project status in `.planning/STATE.md` and `.planning/ROADMAP.md` rather than re-discovering project state across conversation turns.
3. **Respect the Token Budget:** Keep prompt context concise. Target $< 12\text{k}$ active working context per subagent turn.
4. **Deterministic Validation:** Run `pytest` after edits to verify regressions immediately.

---

## 3. Subsystem Architecture Map

| Subsystem | Key Module | Primary Responsibility | Ponytail Constraint |
| :--- | :--- | :--- | :--- |
| **Accounts** | `content_ai.accounts` | Fernet encrypted credential storage, health tracking | Use stdlib `sqlite3` or JSON store; no heavyweight ORM |
| **Audio** | `content_ai.audio` | EBU R128 (-14 LUFS) DSP, forced alignment, beat detection | Leverage NumPy array operations, no redundant audio wrappers |
| **Carousel** | `content_ai.carousel` | Multi-slide carousel graphics & LinkedIn PDF generation | Direct Pillow drawing; reuse existing font caches |
| **Creation** | `content_ai.creation` | 7 short-form video formats, overlays, captions, kinetic pills | Use OpenCV NumPy arrays and FFmpeg direct calls |
| **Creative** | `content_ai.creative` | One-take cutting, B-roll collage, timeline export (OTIO/FCPXML) | Lightweight XML/JSON serializers |
| **Images** | `content_ai.images` | Multi-provider social images (DALL-E, Flux, Public AI) | Shared abstract provider base; simple httpx streaming |
| **Intelligence** | `content_ai.intelligence`| G6 Gauntlet (12 checks), Effort Matrix, **Graphify Engine** | Deterministic AST parsing; zero heavyweight graph DBs |
| **Motion** | `content_ai.motion` | Film stylist, smart reframer, sound designer, broll cutaways | Pure matrix transforms & OpenCV frame processors |
| **Publishing** | `content_ai.publishing` | Postiz bridge, Instagram direct, YouTube Shorts, scheduler | Unified publisher dispatcher; minimal payload builders |
| **Review** | `content_ai.review` | Human-in-the-loop review gate, staging manifests | Atomic JSON read/write in `storage/staged/` |
| **Thumbnails**| `content_ai.thumbnails`| High-CTR covers, viral badge overlays, 9:16 / 1:1 / 16:9 | High-res Pillow compositor |

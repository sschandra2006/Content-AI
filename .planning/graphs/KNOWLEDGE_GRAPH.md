# ContentAI Repository Knowledge Graph

> Generated deterministically via AST Graphify Engine. Follows Ponytail and GSD specifications.

## 1. Executive Summary & Codebase Metrics

- **Source Files Scanned:** 132
- **Total Lines of Code (LOC):** 18,002
- **Estimated Token Footprint:** ~206,278 tokens
- **Total Graph Nodes:** 833 (Modules, Classes, Methods, Functions)
- **Total Structural Edges:** 1,980 (Imports, Calls, Inherits, Defines)
- **Context Query Target:** < 800 tokens (vs ~206,278 whole repo = **99.6% savings**)

## 2. Subsystem Footprint & Token Density

| Subsystem | Files | LOC | Est. Tokens | Classes | Functions | Token Density (Tok/File) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`root`** | 36 | 6,326 | 70,312 | 33 | 258 | 1,953 |
| **`sfx_engine`** | 15 | 3,027 | 37,195 | 20 | 9 | 2,479 |
| **`creation`** | 17 | 2,579 | 28,978 | 23 | 3 | 1,704 |
| **`motion`** | 14 | 1,724 | 19,898 | 22 | 0 | 1,421 |
| **`intelligence`** | 8 | 1,163 | 13,855 | 9 | 1 | 1,731 |
| **`creative`** | 7 | 749 | 8,710 | 9 | 1 | 1,244 |
| **`images`** | 9 | 591 | 6,978 | 10 | 0 | 775 |
| **`publishing`** | 6 | 568 | 6,523 | 5 | 1 | 1,087 |
| **`carousel`** | 4 | 423 | 4,548 | 7 | 0 | 1,137 |
| **`accounts`** | 6 | 395 | 4,439 | 8 | 1 | 739 |
| **`thumbnails`** | 3 | 199 | 2,214 | 3 | 0 | 738 |
| **`review`** | 3 | 131 | 1,473 | 4 | 0 | 491 |
| **`audio`** | 4 | 127 | 1,155 | 3 | 0 | 288 |

## 3. High-Level Subsystem Architecture Graph

```mermaid
flowchart TD
    CLI["CLI: cli.py"] --> ACC["Accounts: content_ai.accounts"]
    CLI --> VID["Video Factory: content_ai.creation"]
    CLI --> REV["Review Gate: content_ai.review"]
    CLI --> PUB["Publishing: content_ai.publishing"]
    CLI --> GAU["Gauntlet: content_ai.intelligence"]
    CLI --> IMG["Images: content_ai.images"]
    CLI --> CAR["Carousel: content_ai.carousel"]
    CLI --> THU["Thumbnails: content_ai.thumbnails"]
    CLI --> MOT["Motion: content_ai.motion"]
    CLI --> GRA["Graphify: content_ai.intelligence.graphify"]

    API["FastAPI: app.py"] --> ACC
    API --> VID
    API --> REV
    API --> PUB
    API --> GRA

    VID --> AUD["Audio DSP: content_ai.audio"]
    VID --> CRE["Creative: content_ai.creative"]
    VID --> MOT
    MOT --> AUD

    REV --> PUB
    PUB --> ACC
    GAU --> VID
```

## 4. End-to-End Data Pipeline & Execution Flow

```mermaid
sequenceDiagram
    autonumber
    actor User as Creator / Agent
    participant CLI as CLI / REST API
    participant Router as TemplateRouter
    participant Factory as UniversalVideoFactory
    participant DSP as AudioDSP (EBU R128)
    participant Gate as ReviewGate
    participant Manifest as batch_manifest.json
    participant Dispatcher as PublisherDispatcher
    participant Platform as Social Networks (IG/TikTok/YT)

    User->>CLI: video create (input video, title, format)
    CLI->>Router: classify_optimal_format()
    Router-->>CLI: format_type
    CLI->>Factory: render_reel()
    Factory->>DSP: normalize_integrated_loudness(-14 LUFS)
    DSP-->>Factory: normalized audio
    Factory-->>Gate: stage_reel(storage/staged/reel_xxx.mp4)
    Gate->>Manifest: record StagedReelIR (status: PENDING)
    User->>CLI: review list & review approve [reel_id]
    CLI->>Gate: approve(reel_id)
    Gate->>Manifest: update status -> APPROVED
    User->>CLI: publish approved
    CLI->>Dispatcher: publish_reel(approved_reel)
    Dispatcher->>Platform: upload and post media
    Dispatcher-->>User: publication confirmation
```

## 5. Key Subsystem Components & Invariants

### 5.1 Accounts & Security (`content_ai.accounts`)
- **`AccountManager` (`manager.py`)**: Central registry for multi-platform social profiles.
- **`EncryptedAccountStore` (`store.py`, `crypto.py`)**: AES-128-CBC encryption at rest using Fernet and `CONTENTAI_SECRET_KEY`.
- **`AccountHealthMonitor` (`health.py`)**: Per-account rate limit checks, token freshness, and profile validation.

### 5.2 Creation & Video Studio (`content_ai.creation`)
- **`UniversalVideoFactory` (`video_factory.py`)**: Orchestrates 7 vertical video formats:
  1. `human_educational`: 4-phase educational overlays, kinetic pills, centered speaker.
  2. `code_velocity`: Monospace syntax diffs, terminal typing.
  3. `financial_explainer`: Accelerating rolling odometer KPI counters.
  4. `saas_blitz`: Isometric popouts, cursor click ripples.
  5. `documentary_collage`: Multi-layer archival collage & Ken Burns zooms.
  6. `split_versus`: 50/50 vertical reaction split.
  7. `tweet_reel`: Viral 3-tier glassmorphism card.
- **`CaptionRenderer` (`captions.py`, `pills.py`)**: Word-by-word kinetic captions with yellow highlight pills.
- **`SafeZoneTutorialCompositor` (`safezone_creator.py`, `overlays.py`)**: Mobile UI boundary compliance (1080x1920).

### 5.3 Review Gate & Safety Invariant (`content_ai.review`)
- **`ReviewGate` (`gate.py`)**: Strict invariant: **zero reels published without explicit human approval**.
- Staging directory: `storage/staged/` with atomic `batch_manifest.json` updates.

### 5.4 Intelligence & Quality (`content_ai.intelligence`)
- **`QualityGauntlet` (`gauntlet.py`)**: 12 pre-flight verification checks (margins, facial occlusion, subtitle drift <= 33ms, corner radius >= 24px).
- **`CodebaseGraphBuilder` (`graphify.py`)**: Deterministic AST knowledge graph and token optimizer.
- **`EffortEraCritic` (`effort_matrix.py`)**: 13 short-form format classifications.

### 5.5 Motion, Creative & Audio (`content_ai.motion`, `content_ai.creative`, `content_ai.audio`)
- **`AudioDSP` (`dsp.py`)**: EBU R128 (-14 LUFS, true peak <= -1.0 dBFS) broadcast normalization.
- **`OneTakeCutter` (`onetake_cutter.py`)**: Automated silence removal and jump-cut synthesis.
- **`TimelineExport` (`timeline_export.py`)**: OpenTimelineIO and Apple FCPXML project exporter.

## 6. Ponytail Token Optimization Benchmark

| Operation | Traditional File Load | Graphify Query | Token Reduction |
| :--- | :--- | :--- | :--- |
| Inspecting `UniversalVideoFactory` | 2,100 tokens + imports (~16,000 tok) | 280 tokens | **98.2%** |
| Inspecting `AccountManager` | 1,800 tokens + models (~9,000 tok) | 310 tokens | **96.5%** |
| Inspecting `ReviewGate` | 1,200 tokens + models (~4,500 tok) | 195 tokens | **95.6%** |
| Codebase Architecture Discovery | ~100,500 tokens (all files) | ~650 tokens (`status`) | **99.3%** |

## 7. GSD Context-Engineering Rules

1. **Query First, Read Never:** Run `content-ai graphify query <term>` before loading whole files into context.
2. **State & Roadmap Grounding:** Review `.planning/STATE.md` and `.planning/ROADMAP.md` at session start.
3. **Ponytail 7-Step Ladder:** Native stdlib -> Existing helpers -> Minimal code.
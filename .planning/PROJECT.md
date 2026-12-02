# ContentAI Project Blueprint (GSD Spec)

## System Identity & Core Purpose
ContentAI is an autonomous multi-account social media manager and high-retention video creation studio. It runs as a Typer CLI application, FastAPI server, and background automation engine.

## Core Architectural Invariants
1. **Zero-Unapproved Publishing:** No media can be published without passing through `content_ai.review.gate.ReviewGate` and being approved in `batch_manifest.json`.
2. **Encrypted Credentials:** All tokens, usernames, and passwords stored in `content_ai.accounts` are encrypted with AES-128-CBC (Fernet) using `settings.secret_key`.
3. **Safe-Zone Geometry:** Vertical short-form videos (1080x1920) must preserve safe margins (top: 220px, bottom: 1560px, left: 100px, right: 920px) to prevent UI occlusion.
4. **EBU R128 Audio Standard:** Audio normalization strictly enforces integrated loudness of -14 LUFS ($\pm 0.5$ LUFS) and true peak $\le -1.0\text{ dBFS}$.
5. **Ponytail Simplicity:** No speculative abstraction layers. Zero redundant wrapper classes. Native stdlib and existing dependencies first.

## Subsystem Matrix
* `content_ai.accounts`: Multi-platform credential encryption, profile management, and health auditing.
* `content_ai.audio`: DSP loudness normalization, beat detection, and forced caption alignment.
* `content_ai.carousel`: Multi-page LinkedIn carousel and social graphic rendering.
* `content_ai.creation`: 7 core video formats, kinetic captions, rounded highlight pills, and safe-zone creator overlays.
* `content_ai.creative`: One-take cutter, collage B-roll generator, timeline export (OTIO/FCPXML).
* `content_ai.images`: Social media static image engine with pluggable AI providers.
* `content_ai.intelligence`: G6 Gauntlet pre-flight verification, Effort-Era matrix, and **Graphify AST Engine**.
* `content_ai.motion`: Dynamic camera moves, film stylist, B-roll cutaway adapter, audio-reactive sound designer.
* `content_ai.publishing`: Postiz bridge, native Instagram/YouTube publishers, rate-limited scheduling dispatcher.
* `content_ai.review`: Staging area, batch manifests, interactive human review CLI.
* `content_ai.thumbnails`: High-CTR video thumbnail generator with viral title cards.

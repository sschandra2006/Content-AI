"""
FastAPI REST API Server for ContentAI.
Provides HTTP endpoints for dashboard integration, account management,
video rendering jobs, review gate workflows, and webhooks.
"""
from fastapi import FastAPI, HTTPException, BackgroundTasks, UploadFile, File, Form
from fastapi.responses import FileResponse, HTMLResponse
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from pathlib import Path

from content_ai.accounts.manager import AccountManager
from content_ai.accounts.models import AccountProfile, SocialPlatform
from content_ai.creation.video_factory import UniversalVideoFactory
from content_ai.creation.models import VisualFormatType
from content_ai.review.gate import ReviewGate
from content_ai.review.models import BatchManifest
from content_ai.publishing.scheduler import PublisherDispatcher
from content_ai.images.engine import SocialImageEngine
from content_ai.images.models import SocialImageRequest, SocialPostFormat
from content_ai.carousel.builder import CarouselBuilder
from content_ai.carousel.models import CarouselAspectRatio
from content_ai.thumbnails.generator import ThumbnailGenerator
from content_ai.thumbnails.models import ThumbnailSpec, ThumbnailFormat
from config import settings

app = FastAPI(
    title="ContentAI API",
    description="Autonomous Multi-Account Social Media Manager & Short-Form Video Studio API",
    version="1.0.0"
)

account_mgr = AccountManager()
video_factory = UniversalVideoFactory()
image_engine = SocialImageEngine()


@app.get("/")
def read_root():
    return {
        "service": "ContentAI",
        "version": "1.0.0",
        "status": "ONLINE",
        "docs": "/docs"
    }


# =========================================================================
# Accounts API
# =========================================================================

class AccountCreateRequest(BaseModel):
    platform: str
    handle: str
    display_name: str = ""
    username: Optional[str] = None
    password: Optional[str] = None
    access_token: Optional[str] = None
    daily_limit: int = 5


@app.get("/api/v1/accounts")
def list_accounts(platform: Optional[str] = None):
    return account_mgr.list_accounts(platform=platform)


@app.post("/api/v1/accounts")
def create_account(req: AccountCreateRequest):
    acc = account_mgr.register_account(
        platform=req.platform,
        handle=req.handle,
        display_name=req.display_name,
        username=req.username,
        password=req.password,
        access_token=req.access_token,
        daily_limit=req.daily_limit
    )
    return acc


@app.get("/api/v1/accounts/health")
def audit_accounts_health():
    return account_mgr.check_all_health()


# =========================================================================
# Video Creation API
# =========================================================================

class VideoRenderRequest(BaseModel):
    input_video_path: str
    title_hook: str = "SAFE ZONE SECRET"
    format_type: str = "human_educational"
    duration: Optional[float] = None
    output_mp4_path: Optional[str] = None


@app.post("/api/v1/video/render")
def render_video(req: VideoRenderRequest):
    in_p = Path(req.input_video_path).resolve()
    if not in_p.exists():
        raise HTTPException(status_code=400, detail=f"Input video not found: {in_p}")

    out_p = req.output_mp4_path or str(settings.staged_dir / f"reel_{in_p.stem}.mp4")

    final_path = video_factory.render_reel(
        format_type=req.format_type,
        source_video_path=str(in_p),
        output_mp4_path=out_p,
        title_hook=req.title_hook,
        duration=req.duration
    )
    return {"status": "SUCCESS", "output_path": final_path}


class VideoCutRequest(BaseModel):
    input_video_path: str
    output_mp4_path: Optional[str] = None
    silence_threshold: float = 0.28


@app.post("/api/v1/video/cut")
def cut_video(req: VideoCutRequest):
    in_p = Path(req.input_video_path).resolve()
    if not in_p.exists():
        raise HTTPException(status_code=400, detail=f"Input video not found: {in_p}")
    out_p = req.output_mp4_path or str(settings.staged_dir / f"onetake_{in_p.stem}.mp4")
    res = video_factory.jumpcut_and_punch_in(str(in_p), out_p, silence_thresh_sec=req.silence_threshold)
    return {"status": "SUCCESS", "output_path": res}


class VideoBentoRequest(BaseModel):
    clips: List[str]
    output_mp4_path: Optional[str] = None
    duration: float = 4.0


@app.post("/api/v1/video/bento")
def bento_video(req: VideoBentoRequest):
    if len(req.clips) < 2 or len(req.clips) > 4:
        raise HTTPException(status_code=400, detail="Bento mosaic requires 2 to 4 clips.")
    out_p = req.output_mp4_path or str(settings.staged_dir / "bento_mosaic.mp4")
    res = video_factory.render_bento_mosaic(req.clips, out_p, duration=req.duration)
    return {"status": "SUCCESS", "output_path": res}


class VideoGradeRequest(BaseModel):
    input_video_path: str
    output_mp4_path: Optional[str] = None
    style: str = "aura_obsidian"


@app.post("/api/v1/video/grade")
def grade_video(req: VideoGradeRequest):
    in_p = Path(req.input_video_path).resolve()
    if not in_p.exists():
        raise HTTPException(status_code=400, detail=f"Input video not found: {in_p}")
    out_p = req.output_mp4_path or str(settings.staged_dir / f"graded_{req.style}_{in_p.name}")
    res = video_factory.apply_cinematic_grade(str(in_p), out_p, style_name=req.style)
    return {"status": "SUCCESS", "output_path": res}


class VideoDirectRequest(BaseModel):
    brief: str
    source_footage: Optional[str] = None
    duration: float = 18.0
    film_style: Optional[str] = None
    output_mp4_path: Optional[str] = None


@app.post("/api/v1/video/direct")
def direct_video(req: VideoDirectRequest):
    out_p = req.output_mp4_path or str(settings.staged_dir / "direct_reel.mp4")
    res = video_factory.render_direct_response_reel(
        brief=req.brief,
        output_mp4_path=out_p,
        source_footage=req.source_footage,
        duration=req.duration,
        film_style=req.film_style
    )
    return res


# =========================================================================
# Image Generation API
# =========================================================================

class ImageCreateRequest(BaseModel):
    prompt: str
    format_type: str = "4:5"
    style: str = "photorealistic"
    headline_text: Optional[str] = None
    subheading_text: Optional[str] = None
    badge_text: Optional[str] = None
    author_handle: Optional[str] = None
    author_name: Optional[str] = None
    provider_preference: Optional[str] = "public_ai"
    output_png_path: Optional[str] = None


@app.post("/api/v1/image/create")
def create_image(req: ImageCreateRequest):
    try:
        fmt = SocialPostFormat(req.format_type)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid format_type: {req.format_type}")

    request_obj = SocialImageRequest(
        prompt=req.prompt,
        format_type=fmt,
        style=req.style,
        headline_text=req.headline_text,
        subheading_text=req.subheading_text,
        badge_text=req.badge_text,
        author_handle=req.author_handle,
        author_name=req.author_name,
        provider_preference=req.provider_preference
    )
    res = image_engine.generate_post_image(request_obj, output_png_path=req.output_png_path)
    return {
        "status": "SUCCESS",
        "image_path": res.image_path,
        "width": res.width,
        "height": res.height,
        "format": res.format_type.value,
        "provider": res.provider,
        "prompt_used": res.prompt_used
    }


# =========================================================================
# Carousel Studio API
# =========================================================================

class CarouselCreateRequest(BaseModel):
    topic: str
    num_slides: int = 5
    aspect_ratio: str = "4:5"
    author_handle: str = "@creator"
    author_name: str = "Creator"
    output_dir: Optional[str] = None
    generate_pdf: bool = True


@app.post("/api/v1/carousel/create")
def create_carousel(req: CarouselCreateRequest):
    try:
        ar = CarouselAspectRatio(req.aspect_ratio)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid aspect_ratio: {req.aspect_ratio}")

    project = CarouselBuilder.create_project_outline(
        topic=req.topic,
        num_slides=req.num_slides,
        aspect_ratio=ar,
        author_handle=req.author_handle,
        author_name=req.author_name
    )
    result = CarouselBuilder.render_carousel_deck(
        project=project,
        output_dir=req.output_dir,
        generate_pdf=req.generate_pdf
    )
    return {
        "status": "SUCCESS",
        "project_id": result["project_id"],
        "topic": result["topic"],
        "total_slides": result["total_slides"],
        "output_directory": result["output_directory"],
        "slide_images": result["slide_images"],
        "pdf_document": result["pdf_document"]
    }


# =========================================================================
# Thumbnail & Cover API
# =========================================================================

class ThumbnailCreateRequest(BaseModel):
    video_path: Optional[str] = None
    background_image_path: Optional[str] = None
    title_hook: str = "WATCH NOW"
    subtitle_text: Optional[str] = None
    badge_text: Optional[str] = "NEW SECRET"
    format_type: str = "9:16"
    timestamp_sec: float = 1.0
    output_png_path: Optional[str] = None


@app.post("/api/v1/thumbnail/create")
def create_thumbnail(req: ThumbnailCreateRequest):
    try:
        fmt = ThumbnailFormat(req.format_type)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid format_type: {req.format_type}")

    spec = ThumbnailSpec(
        video_path=req.video_path,
        background_image_path=req.background_image_path,
        title_hook=req.title_hook,
        subtitle_text=req.subtitle_text,
        badge_text=req.badge_text,
        format_type=fmt,
        timestamp_sec=req.timestamp_sec,
        output_png_path=req.output_png_path
    )
    res_path = ThumbnailGenerator.generate_thumbnail(spec)
    return {
        "status": "SUCCESS",
        "thumbnail_path": res_path,
        "format": fmt.value
    }


# =========================================================================
# Review Gate API
# =========================================================================

@app.get("/api/v1/review/manifest")
def get_manifest():
    manifest_file = settings.staged_dir / "batch_manifest.json"
    if not manifest_file.exists():
        raise HTTPException(status_code=404, detail="No batch manifest found.")
    gate = ReviewGate(str(manifest_file))
    return gate.get_summary()


class ApprovalRequest(BaseModel):
    reel_ids: Optional[List[str]] = None
    approve_all: bool = False


@app.post("/api/v1/review/approve")
def approve_reels(req: ApprovalRequest):
    manifest_file = settings.staged_dir / "batch_manifest.json"
    if not manifest_file.exists():
        raise HTTPException(status_code=404, detail="No batch manifest found.")
    gate = ReviewGate(str(manifest_file))
    target = None if req.approve_all else req.reel_ids
    approved = gate.approve(target)
    return {"approved_count": len(approved), "approved_ids": approved}


# =========================================================================
# Publishing API
# =========================================================================

@app.post("/api/v1/publish/approved")
def publish_approved_reels():
    manifest_file = settings.staged_dir / "batch_manifest.json"
    if not manifest_file.exists():
        raise HTTPException(status_code=404, detail="No batch manifest found.")
    gate = ReviewGate(str(manifest_file))
    approved = gate.get_approved_reels()

    dispatcher = PublisherDispatcher(account_mgr=account_mgr)
    results = [dispatcher.publish_reel(r) for r in approved]
    return {"published_reels": len(results), "details": results}


# =========================================================================
# Graphify & Knowledge Graph API (GSD / Ponytail Token Optimizer)
# =========================================================================

@app.get("/api/v1/graph/status")
def get_graph_status():
    """Returns total node counts, edge counts, and token footprints across subsystems."""
    from content_ai.intelligence.graphify import CodebaseGraphBuilder
    builder = CodebaseGraphBuilder()
    data = builder.build()
    return data["stats"]


@app.get("/api/v1/graph/query")
def query_graph(term: str):
    """Sub-500 token query into symbols, classes, functions, calls, and dependencies."""
    from content_ai.intelligence.graphify import CodebaseGraphBuilder
    builder = CodebaseGraphBuilder()
    builder.build()
    return builder.query(term)


@app.post("/api/v1/graph/build")
def build_graph():
    """Builds and serializes .planning/graphs/codebase_graph.json and KNOWLEDGE_GRAPH.md."""
    from content_ai.intelligence.graphify import CodebaseGraphBuilder
    builder = CodebaseGraphBuilder()
    json_path, md_path = builder.save()
    return {
        "status": "SUCCESS",
        "json_path": str(json_path),
        "md_path": str(md_path)
    }


@app.get("/api/v1/graph/audit")
def audit_tokens():
    """Audits codebase through the Ponytail lens to identify token bloat and refactoring candidates."""
    from content_ai.intelligence.graphify import CodebaseGraphBuilder
    builder = CodebaseGraphBuilder()
    return builder.token_audit()


# =========================================================================
# Ingestion & Video Pipeline API (yt-dlp & Ingestion)
# =========================================================================

class IngestRequest(BaseModel):
    url: str
    name: Optional[str] = None


@app.post("/api/v1/ingest/audio")
def ingest_audio_endpoint(req: IngestRequest):
    """Downloads audio track directly into storage/music/."""
    from content_ai.creation.ingestion import MediaIngestionPipeline
    pipeline = MediaIngestionPipeline()
    return pipeline.download_audio(req.url, output_name=req.name)


@app.post("/api/v1/ingest/video")
def ingest_video_endpoint(req: IngestRequest):
    """Downloads video directly into storage/content/."""
    from content_ai.creation.ingestion import MediaIngestionPipeline
    pipeline = MediaIngestionPipeline()
    return pipeline.download_video(req.url, output_name=req.name)


# =========================================================================
# Intelligence & SEO API (Instagram Agent Skills & Claude SEO)
# =========================================================================

class HookScoreRequest(BaseModel):
    hook_text: str


class SEORequest(BaseModel):
    title_hook: str
    topic: str = "ai_tools"
    platform: str = "instagram"


@app.post("/api/v1/intelligence/hook-score")
def score_hook_endpoint(req: HookScoreRequest):
    """Evaluates hook retention score, viral archetype, and drop-off probability."""
    from content_ai.intelligence.hook_scorer import ViralHookScorer
    scorer = ViralHookScorer()
    return scorer.score_hook(req.hook_text)


@app.post("/api/v1/intelligence/seo")
def generate_seo_endpoint(req: SEORequest):
    """Generates platform-tailored algorithmic captions and hashtags."""
    from content_ai.intelligence.hook_scorer import ViralHookScorer
    scorer = ViralHookScorer()
    return scorer.generate_seo_metadata(req.title_hook, topic=req.topic, platform=req.platform)


# =========================================================================
# Creative Retake Scrubber API (Ghost Editor)
# =========================================================================

class ScrubRetakesRequest(BaseModel):
    segments: List[Dict[str, Any]]


@app.post("/api/v1/creative/scrub-retakes")
def scrub_retakes_endpoint(req: ScrubRetakesRequest):
    """Detects and discards aborted takes, producing an optimal Edit Decision List (EDL)."""
    from content_ai.creative.retake_scrubber import RetakeScrubber
    scrubber = RetakeScrubber()
    report = scrubber.scrub_transcript(req.segments)
    edl = scrubber.generate_edl(req.segments)
    return {
        "total_takes": report.total_takes,
        "retained_takes": report.retained_takes,
        "discarded_takes": report.discarded_takes,
        "saved_duration_sec": report.saved_duration_sec,
        "retained_timeline": report.retained_timeline,
        "edl": edl
    }


# =========================================================================
# Viral Reels Innovations API (DM Funnel, Safe-Zone Linting & Loop Audit)
# =========================================================================

class DMFunnelRequest(BaseModel):
    topic: str
    keyword: Optional[str] = None
    asset: Optional[str] = None


@app.post("/api/v1/intelligence/dm-funnel")
def dm_funnel_endpoint(req: DMFunnelRequest):
    """Generates ManyChat-compliant DM automation funnels and keyword triggers."""
    from content_ai.intelligence.dm_funnel import DMFunnelGenerator
    gen = DMFunnelGenerator()
    pkg = gen.generate(topic=req.topic, custom_keyword=req.keyword, custom_asset=req.asset)
    return {
        "keyword": pkg.keyword,
        "asset_name": pkg.asset_name,
        "spoken_cta": pkg.spoken_cta,
        "pill_text": pkg.pill_text,
        "pill_overlay_box": pkg.pill_overlay_box,
        "caption_first_line": pkg.caption_first_line,
        "manychat_trigger": pkg.manychat_trigger
    }


class SafeZoneLintRequest(BaseModel):
    x1: int
    y1: int
    x2: int
    y2: int


@app.post("/api/v1/intelligence/safezone-lint")
def safezone_lint_endpoint(req: SafeZoneLintRequest):
    """Validates and auto-fits bounding box within 1080x1920 mobile safe zones."""
    from content_ai.intelligence.safezone_linter import SafeZoneLinter
    linter = SafeZoneLinter()
    res = linter.lint_box(req.x1, req.y1, req.x2, req.y2)
    return {
        "passed": res.passed,
        "violations": res.violations,
        "original_box": res.original_box,
        "corrected_box": res.corrected_box,
        "occlusion_risk_score": res.occlusion_risk_score
    }


class LoopAuditRequest(BaseModel):
    opening_sentence: str
    closing_sentence: str


@app.post("/api/v1/creative/audit-loop")
def audit_loop_endpoint(req: LoopAuditRequest):
    """Audits seamless audio and script looping between video ending and opening hook."""
    from content_ai.creative.loop_synthesizer import SeamlessLoopSynthesizer
    synth = SeamlessLoopSynthesizer()
    res = synth.audit_loop(req.opening_sentence, req.closing_sentence)
    return {
        "loop_score": res.loop_score,
        "is_seamless": res.is_seamless,
        "transition_type": res.transition_type,
        "recommended_bridge": res.recommended_bridge,
        "crossfade_duration_ms": res.crossfade_duration_ms
    }


# =========================================================================
# Meme Generator & Cutaways API
# =========================================================================

@app.get("/api/v1/meme/archetypes")
def list_meme_archetypes():
    """Returns all built-in reaction meme archetypes with trigger keywords and SFX."""
    from content_ai.creation.meme_generator import MemeArchetypeCatalog
    return MemeArchetypeCatalog.list_archetypes()


class MemeSuggestRequest(BaseModel):
    text: str


@app.post("/api/v1/meme/suggest")
def suggest_meme_endpoint(req: MemeSuggestRequest):
    """Suggests the best reaction meme archetype and audio SFX for a narrative moment."""
    from content_ai.creation.meme_generator import MemeArchetypeCatalog
    match = MemeArchetypeCatalog.match_transcript_text(req.text)
    if not match:
        raise HTTPException(status_code=404, detail="No matching meme archetype found")
    return match


class MemeCardRequest(BaseModel):
    caption: str
    archetype_id: str = "wait_what"
    card_theme: str = "dark"
    media_image_path: Optional[str] = None
    output_filename: Optional[str] = None


@app.post("/api/v1/meme/card")
def create_meme_card_endpoint(req: MemeCardRequest):
    """Renders a 9:16 vertical meme card adhering to mobile safe zones."""
    from content_ai.creation.meme_generator import MemePlateGenerator
    out_name = req.output_filename or f"meme_{req.archetype_id}.png"
    out_path = settings.storage_dir / "content" / out_name
    res_path = MemePlateGenerator.create_meme_card(
        caption_text=req.caption,
        output_path=str(out_path),
        media_image_path=req.media_image_path,
        archetype_id=req.archetype_id,
        card_theme=req.card_theme
    )
    return {"status": "SUCCESS", "output_path": res_path}


class MemePlanRequest(BaseModel):
    word_segments: List[Dict[str, Any]]
    max_memes: int = 2
    min_spacing_sec: float = 8.0


@app.post("/api/v1/meme/plan")
def plan_memes_endpoint(req: MemePlanRequest):
    """Analyzes timestamped transcript segments and proposes optimal meme cutaways."""
    from content_ai.creation.meme_generator import VideoMemeInjector
    planned = VideoMemeInjector.auto_plan_memes_from_transcript(
        word_segments=req.word_segments,
        max_memes=req.max_memes,
        min_spacing_sec=req.min_spacing_sec
    )
    return {"planned_memes": planned, "count": len(planned)}


# =========================================================================
# Universal AI Sound Effects Engine API & Studio UI
# =========================================================================

_sfx_engine = None


def get_sfx_engine():
    global _sfx_engine
    if _sfx_engine is None:
        from content_ai.sfx_engine.pipeline import UniversalSoundEngine
        _sfx_engine = UniversalSoundEngine()
    return _sfx_engine


def _safe_workspace_path(path_str: str) -> Path:
    p = Path(path_str)
    resolved = (p if p.is_absolute() else (settings.base_dir / p)).resolve()
    if settings.base_dir.resolve() not in resolved.parents and resolved != settings.base_dir.resolve():
        raise HTTPException(status_code=403, detail="Path outside workspace is not allowed.")
    return resolved


@app.get("/sfx-studio", response_class=HTMLResponse)
def sfx_studio_ui():
    """Interactive 6-layer SFX Management Studio UI."""
    from content_ai.sfx_engine.studio_ui import SFX_STUDIO_HTML
    return HTMLResponse(content=SFX_STUDIO_HTML)


@app.post("/api/v1/sfx/bootstrap")
def sfx_bootstrap():
    eng = get_sfx_engine()
    count = eng.bootstrap_library()
    return {"status": "SUCCESS", "total_assets": count}


@app.get("/api/v1/sfx/assets")
def sfx_list_assets(q: Optional[str] = None, category: Optional[str] = None, mood: Optional[str] = None):
    eng = get_sfx_engine()
    assets = eng.asset_manager.search(q or "", category=category or None, mood=mood or None)
    return {"count": len(assets), "assets": [a.model_dump() for a in assets]}


@app.get("/api/v1/sfx/assets/{asset_id}/audio")
def sfx_preview_asset_audio(asset_id: str):
    eng = get_sfx_engine()
    meta = eng.asset_manager.get_asset(asset_id)
    if not meta:
        raise HTTPException(status_code=404, detail="SFX asset not found")
    p = eng.asset_manager.resolve_path(meta)
    if not p.exists():
        raise HTTPException(status_code=404, detail="Audio file missing on disk")
    return FileResponse(path=str(p), filename=p.name)


class SFXUpdateAssetRequest(BaseModel):
    category: Optional[str] = None
    mood: Optional[str] = None
    recommended_volume: Optional[float] = None
    tags: Optional[List[str]] = None


@app.patch("/api/v1/sfx/assets/{asset_id}")
def sfx_update_asset(asset_id: str, req: SFXUpdateAssetRequest):
    eng = get_sfx_engine()
    meta = eng.asset_manager.get_asset(asset_id)
    if not meta:
        raise HTTPException(status_code=404, detail="SFX asset not found")
    updates = {k: v for k, v in req.model_dump().items() if v is not None}
    updated = meta.model_copy(update=updates)
    eng.asset_manager._catalog[asset_id] = updated
    eng.asset_manager.save_catalog()
    return updated.model_dump()


@app.post("/api/v1/sfx/upload")
async def sfx_upload_audio(file: UploadFile = File(...), category: str = Form("cartoon")):
    eng = get_sfx_engine()
    dest_dir = eng.asset_manager.sfx_dir / category
    dest_dir.mkdir(parents=True, exist_ok=True)
    safe_name = Path(file.filename or "uploaded.wav").name
    dest = dest_dir / safe_name
    content = await file.read()
    dest.write_bytes(content)
    cls_info = eng.classifier.classify(dest, hint_category=category)
    meta = eng.asset_manager.register_asset(
        dest,
        category=category,
        subcategory=cls_info["subcategory"],
        tags=cls_info["tags"],
        mood=cls_info["mood"],
        recommended_volume=cls_info["recommended_volume"],
    )
    return {"status": "SUCCESS", "asset": meta.model_dump()}


class SFXExtractRequest(BaseModel):
    source_path: str
    manual_boundaries: Optional[List[List[float]]] = None
    name_prefix: Optional[str] = None


@app.post("/api/v1/sfx/extract")
def sfx_extract_compilation(req: SFXExtractRequest):
    eng = get_sfx_engine()
    src = _safe_workspace_path(req.source_path)
    if not src.exists():
        raise HTTPException(status_code=404, detail=f"Source audio not found: {src}")
    bounds = [(float(a), float(b)) for a, b in req.manual_boundaries] if req.manual_boundaries else None
    events = eng.extractor.extract_from_file(src, manual_boundaries=bounds, name_prefix=req.name_prefix)
    return {"count": len(events), "events": [e.model_dump() for e in events]}


@app.get("/api/v1/sfx/transition")
def sfx_get_default_transition():
    eng = get_sfx_engine()
    aid = eng.transition_engine.get_active_transition_asset_id()
    return {"default_asset_id": aid, "default_path": str(eng.transition_engine.default_path)}


class SetTransitionRequest(BaseModel):
    asset_id: str
    volume: Optional[float] = None


@app.post("/api/v1/sfx/transition/default")
def sfx_set_default_transition(req: SetTransitionRequest):
    eng = get_sfx_engine()
    try:
        return eng.transition_engine.set_default_transition(req.asset_id, volume=req.volume)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc))


class SFXProcessVideoRequest(BaseModel):
    video_path: str
    output_path: Optional[str] = None
    storyboard_path: Optional[str] = None
    music_path: Optional[str] = None
    manual_overrides: Optional[Dict[str, str]] = None


@app.post("/api/v1/sfx/process")
def sfx_process_video(req: SFXProcessVideoRequest):
    eng = get_sfx_engine()
    src_v = _safe_workspace_path(req.video_path)
    if not src_v.exists():
        raise HTTPException(status_code=404, detail=f"Video not found: {src_v}")
    out_v = _safe_workspace_path(req.output_path) if req.output_path else src_v.with_name(f"{src_v.stem}_sfx_enhanced.mp4")
    sb_p = _safe_workspace_path(req.storyboard_path) if req.storyboard_path else None
    bgm_p = _safe_workspace_path(req.music_path) if req.music_path else None
    return eng.process_video(
        video_path=src_v,
        output_path=out_v,
        storyboard_path=sb_p,
        music_path=bgm_p,
        manual_overrides=req.manual_overrides,
    )


class TimelinePlacementPatch(BaseModel):
    timeline_path: str
    placement_id: str
    start_time: Optional[float] = None
    volume: Optional[float] = None


@app.patch("/api/v1/sfx/timeline/placement")
def sfx_update_timeline_placement(req: TimelinePlacementPatch):
    from content_ai.sfx_engine.timeline_sync import TimelineSynchronizationEngine
    tl_p = _safe_workspace_path(req.timeline_path)
    tl = TimelineSynchronizationEngine.load_json(tl_p)
    updated = tl.update_placement(req.placement_id, start_time=req.start_time, volume=req.volume)
    if not updated:
        raise HTTPException(status_code=404, detail="Placement not found")
    tl.save_json(tl_p)
    return {"updated": updated.model_dump(), "timeline": tl.layer_summary()}


class TimelinePlacementDelete(BaseModel):
    timeline_path: str
    placement_id: str


@app.delete("/api/v1/sfx/timeline/placement")
def sfx_delete_timeline_placement(req: TimelinePlacementDelete):
    from content_ai.sfx_engine.timeline_sync import TimelineSynchronizationEngine
    tl_p = _safe_workspace_path(req.timeline_path)
    tl = TimelineSynchronizationEngine.load_json(tl_p)
    if not tl.remove_placement(req.placement_id):
        raise HTTPException(status_code=404, detail="Placement not found")
    tl.save_json(tl_p)
    return {"status": "REMOVED", "timeline": tl.layer_summary()}


class RegenerateAudioRequest(BaseModel):
    source_video_path: str
    timeline_path: str
    output_video_path: Optional[str] = None


@app.post("/api/v1/sfx/regenerate")
def sfx_regenerate_audio(req: RegenerateAudioRequest):
    eng = get_sfx_engine()
    src_v = _safe_workspace_path(req.source_video_path)
    tl_p = _safe_workspace_path(req.timeline_path)
    out_v = _safe_workspace_path(req.output_video_path) if req.output_video_path else src_v.with_name(f"{src_v.stem}_sfx_enhanced.mp4")
    return eng.regenerate_audio_only(src_v, tl_p, out_v)


@app.get("/api/v1/sfx/media")
def sfx_serve_media(path: str):
    p = _safe_workspace_path(path)
    if not p.exists():
        raise HTTPException(status_code=404, detail="Media file not found")
    return FileResponse(path=str(p), filename=p.name)






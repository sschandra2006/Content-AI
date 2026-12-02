"""
ContentAI CLI: Standalone Command-Line Interface for Short-Form Video Studio & Multi-Account Manager.
"""
import typer
from rich.console import Console
from rich.table import Table
from pathlib import Path
from typing import Optional, List
import json
import uvicorn

from content_ai.accounts.manager import AccountManager
from content_ai.accounts.models import SocialPlatform
from content_ai.creation.video_factory import UniversalVideoFactory
from content_ai.creation.models import VisualFormatType
from content_ai.creation.router import TemplateRouter
from content_ai.review.gate import ReviewGate
from content_ai.review.models import BatchManifest, StagedReelIR, ReelStatus
from content_ai.publishing.scheduler import PublisherDispatcher
from content_ai.images.engine import SocialImageEngine
from content_ai.images.models import SocialImageRequest, SocialPostFormat
from content_ai.carousel.builder import CarouselBuilder
from content_ai.carousel.models import CarouselAspectRatio
from content_ai.thumbnails.generator import ThumbnailGenerator
from content_ai.thumbnails.models import ThumbnailSpec, ThumbnailFormat
from config import settings

app = typer.Typer(
    name="content-ai",
    help="Autonomous Multi-Account Social Media Manager & Short-Form Video Creation Studio"
)
account_app = typer.Typer(help="Manage social media accounts and credentials")
video_app = typer.Typer(help="Generate short-form vertical videos across 7 formats")
image_app = typer.Typer(help="Generate social media feed graphics, banners, and square posts")
carousel_app = typer.Typer(help="Generate multi-slide social carousels and LinkedIn PDFs")
thumbnail_app = typer.Typer(help="Generate high-CTR video thumbnails and reel covers")
review_app = typer.Typer(help="Review and approve staged reels before publishing")
graphify_app = typer.Typer(help="AST Knowledge Graph and Ponytail token optimizer")
ingest_app = typer.Typer(help="Download audio, music, and B-roll via yt-dlp")
hook_app = typer.Typer(help="Score viral hooks and generate algorithmic SEO tags")
meme_app = typer.Typer(help="Generate viral meme cards, stickers, and reaction cutaways")
sfx_app = typer.Typer(help="Universal AI Sound Effects Engine (extract, classify, sync, mix, QC)")

app.add_typer(account_app, name="account")
app.add_typer(video_app, name="video")
app.add_typer(image_app, name="image")
app.add_typer(carousel_app, name="carousel")
app.add_typer(thumbnail_app, name="thumbnail")
app.add_typer(review_app, name="review")
app.add_typer(graphify_app, name="graphify")
app.add_typer(ingest_app, name="ingest")
app.add_typer(hook_app, name="hook")
app.add_typer(meme_app, name="meme")
app.add_typer(sfx_app, name="sfx")

console = Console()


# =========================================================================
# Account Commands
# =========================================================================

@account_app.command("add")
def account_add(
    platform: str = typer.Option(..., "--platform", "-p", help="instagram, tiktok, youtube_shorts, twitter, linkedin"),
    handle: str = typer.Option(..., "--handle", "-h", help="Account handle (e.g. @creator)"),
    name: str = typer.Option("", "--name", "-n", help="Channel / Creator display name"),
    username: Optional[str] = typer.Option(None, "--username", "-u"),
    password: Optional[str] = typer.Option(None, "--password"),
    token: Optional[str] = typer.Option(None, "--token"),
    refresh_token: Optional[str] = typer.Option(None, "--refresh-token"),
    client_id: Optional[str] = typer.Option(None, "--client-id"),
    client_secret: Optional[str] = typer.Option(None, "--client-secret"),
    ig_user_id: Optional[str] = typer.Option(None, "--ig-user-id", help="Instagram Business/Creator numeric User ID"),
    daily_limit: int = typer.Option(5, "--limit", "-l", help="Daily publication limit")
):
    """Registers a new social account profile into encrypted storage."""
    mgr = AccountManager()
    session_data = {"ig_user_id": ig_user_id} if ig_user_id else None
    acc = mgr.register_account(
        platform=platform,
        handle=handle,
        display_name=name,
        username=username,
        password=password,
        access_token=token,
        refresh_token=refresh_token,
        api_key=client_id,
        api_secret=client_secret,
        session_data=session_data,
        daily_limit=daily_limit
    )
    console.print(f"[bold green]Successfully registered account:[/] {acc.handle} ({acc.platform.value}) -> [cyan]{acc.id}[/]")


@account_app.command("connect-youtube")
def account_connect_youtube(
    handle: str = typer.Option(..., "--handle", "-h", help="Your YouTube channel handle (e.g. @YourChannel)"),
    client_secrets: str = typer.Option(..., "--client-secrets", "-c", help="Path to Google OAuth client_secret.json"),
    name: str = typer.Option("", "--name", "-n", help="Channel display name"),
    daily_limit: int = typer.Option(2, "--limit", "-l", help="Daily upload limit"),
    port: int = typer.Option(8765, "--port", help="Local OAuth callback port"),
):
    """Authorizes a YouTube Shorts channel via browser OAuth2 and saves encrypted tokens."""
    from content_ai.publishing.youtube import authorize_youtube_oauth
    tokens = authorize_youtube_oauth(client_secrets, port=port)
    mgr = AccountManager()
    acc = mgr.register_account(
        platform=SocialPlatform.YOUTUBE_SHORTS,
        handle=handle,
        display_name=name,
        access_token=tokens["access_token"],
        refresh_token=tokens.get("refresh_token"),
        api_key=tokens["client_id"],
        api_secret=tokens["client_secret"],
        session_data={"scopes": tokens.get("scopes", [])},
        daily_limit=daily_limit,
    )
    console.print(f"[bold green]Connected YouTube channel:[/] {acc.handle} -> [cyan]{acc.id}[/]")


@account_app.command("connect-instagram")
def account_connect_instagram(
    handle: str = typer.Option(..., "--handle", "-h", help="Your Instagram handle (e.g. @yourhandle)"),
    ig_user_id: str = typer.Option(..., "--ig-user-id", help="Instagram Professional numeric User ID"),
    token: str = typer.Option(..., "--token", "-t", prompt=True, hide_input=True, help="Meta Graph API User Access Token"),
    name: str = typer.Option("", "--name", "-n", help="Display name"),
    daily_limit: int = typer.Option(2, "--limit", "-l", help="Daily upload limit"),
    verify: bool = typer.Option(True, "--verify/--no-verify", help="Verify token against Meta Graph API before saving"),
):
    """Verifies and stores an Instagram Professional Graph API account cleanly without CLI history exposure."""
    from content_ai.publishing.instagram import InstagramPublisher
    if verify:
        info = InstagramPublisher.verify_account(ig_user_id, token)
        console.print(f"[dim]Verified Graph API account:[/] @{info.get('username', handle.lstrip('@'))} (ID {info.get('id')})")
    mgr = AccountManager()
    acc = mgr.register_account(
        platform=SocialPlatform.INSTAGRAM,
        handle=handle,
        display_name=name,
        access_token=token,
        session_data={"ig_user_id": ig_user_id},
        daily_limit=daily_limit,
    )
    console.print(f"[bold green]Connected Instagram account:[/] {acc.handle} -> [cyan]{acc.id}[/]")


@account_app.command("list")
def account_list(
    platform: Optional[str] = typer.Option(None, "--platform", "-p"),
    active_only: bool = typer.Option(False, "--active", "-a")
):
    """Lists all configured social accounts and their operational status."""
    mgr = AccountManager()
    accounts = mgr.list_accounts(platform=platform, active_only=active_only)

    if not accounts:
        console.print("[yellow]No accounts configured yet. Add one with 'content-ai account add'.[/]")
        return

    table = Table(title="Configured Social Media Accounts")
    table.add_column("Account ID", style="cyan")
    table.add_column("Platform", style="magenta")
    table.add_column("Handle", style="green")
    table.add_column("Display Name")
    table.add_column("Status", style="bold")
    table.add_column("Posts Today")
    table.add_column("Daily Limit")

    for a in accounts:
        status_color = "green" if a.status.value == "ACTIVE" else "red"
        table.add_row(
            a.id,
            a.platform.value,
            a.handle,
            a.display_name,
            f"[{status_color}]{a.status.value}[/]",
            str(a.posts_published_today),
            str(a.daily_post_limit)
        )

    console.print(table)


@account_app.command("check")
def account_check():
    """Runs health and rate-limit audit across all configured accounts."""
    mgr = AccountManager()
    reports = mgr.check_all_health()

    table = Table(title="Account Health Audit")
    table.add_column("Handle", style="green")
    table.add_column("Platform")
    table.add_column("Healthy", style="bold")
    table.add_column("Issues / Notes")

    for r in reports:
        health_str = "[green]YES[/]" if r["healthy"] else "[red]NO[/]"
        issues_str = "; ".join(r["issues"]) if r["issues"] else "[dim]All checks passed[/]"
        table.add_row(r["handle"], r["platform"], health_str, issues_str)

    console.print(table)


@account_app.command("remove")
def account_remove(account_id: str = typer.Argument(..., help="Account ID to delete")):
    """Deletes an account from encrypted storage."""
    mgr = AccountManager()
    if mgr.remove_account(account_id):
        console.print(f"[green]Removed account {account_id}.[/]")
    else:
        console.print(f"[red]Account {account_id} not found.[/]")


# =========================================================================
# Video Creation Commands
# =========================================================================

@video_app.command("create")
def video_create(
    input_video: str = typer.Option(..., "--input", "-i", help="Path to input raw footage or screen recording"),
    title: str = typer.Option("SAFE ZONE SECRET", "--title", "-t", help="Upper title hook text"),
    format_type: Optional[str] = typer.Option(None, "--format", "-f", help="human_educational, code_velocity, metric_explainer, tweet_aura, etc."),
    output_mp4: Optional[str] = typer.Option(None, "--output", "-o", help="Target output MP4 path"),
    duration: Optional[float] = typer.Option(None, "--duration", "-d", help="Target duration in seconds")
):
    """Renders a single high-retention short-form video matching the chosen or inferred format."""
    in_p = Path(input_video).resolve()
    if not in_p.exists():
        console.print(f"[red]Error: Input video '{input_video}' does not exist.[/]")
        raise typer.Exit(code=1)

    # Auto-route format if not explicitly provided
    if not format_type:
        routing = TemplateRouter.route_format(source_video=str(in_p), brief_or_text=title)
        fmt = routing["format_type"]
        console.print(f"[dim]Auto-classified visual format:[/] [cyan]{fmt.value}[/] ([dim]confidence: {routing['confidence']}[/])")
    else:
        fmt = VisualFormatType(format_type)

    out_p = output_mp4 or str(settings.staged_dir / f"reel_{in_p.stem}.mp4")

    console.print(f"[bold cyan]Rendering {fmt.value} reel...[/]")
    factory = UniversalVideoFactory()
    final_path = factory.render_reel(
        format_type=fmt,
        source_video_path=str(in_p),
        output_mp4_path=out_p,
        title_hook=title,
        duration=duration
    )
    console.print(f"[bold green]Render complete:[/] {final_path}")


@video_app.command("batch")
def video_batch(
    content_dir: str = typer.Option("./storage/content", "--content", "-c"),
    music_dir: str = typer.Option("./storage/music", "--music", "-m"),
    count: int = typer.Option(5, "--count", "-n", help="Number of reels to render"),
    format_type: str = typer.Option("human_educational", "--format", "-f"),
    duration: float = typer.Option(29.7, "--duration", "-d")
):
    """Batch renders short-form reels and stages them for human review."""
    c_p = Path(content_dir).resolve()
    videos = list(c_p.glob("*.mp4")) + list(c_p.glob("*.mov"))

    if not videos:
        console.print(f"[red]No video files found in {c_p}. Place footage there first.[/]")
        raise typer.Exit(code=1)

    factory = UniversalVideoFactory()
    manifest_items = []
    out_staging = settings.staged_dir
    out_staging.mkdir(parents=True, exist_ok=True)

    titles = [
        "SAFE ZONE SECRET", "STOP LOSING VIEWS", "WHY YOUR REELS DIE",
        "THE 1.8S HOOK FORMULA", "PERFECT MOBILE EDIT", "AVOID DANGER ZONES",
        "VIRAL CAPTION SECRET", "RETENTION MASTERCLASS"
    ]

    console.print(f"[bold cyan]Starting batch render of {count} reels ({format_type})...[/]")
    for i in range(1, count + 1):
        reel_id = f"reel_{i:02d}"
        vid_src = str(videos[(i - 1) % len(videos)])
        title_hook = titles[(i - 1) % len(titles)]
        out_video = out_staging / f"{reel_id}_{format_type}.mp4"

        factory.render_reel(
            format_type=format_type,
            source_video_path=vid_src,
            output_mp4_path=str(out_video),
            title_hook=title_hook,
            duration=duration
        )

        manifest_items.append(StagedReelIR(
            id=reel_id,
            title=title_hook,
            format_type=format_type,
            video_path=str(out_video),
            duration_seconds=duration,
            status=ReelStatus.PENDING_REVIEW,
            caption=f"{title_hook}\n\nNever place text outside safe zones! 👇 #tutorial #videoediting #reels"
        ))

    manifest_obj = BatchManifest(
        batch_id=f"batch_{int(Path(out_staging).stat().st_mtime)}",
        total_reels=len(manifest_items),
        staging_directory=str(out_staging),
        reels=manifest_items
    )
    manifest_path = out_staging / "batch_manifest.json"
    manifest_path.write_text(manifest_obj.model_dump_json(indent=2), encoding="utf-8")

    console.print(f"[bold green]Batch render complete! {len(manifest_items)} reels staged at {out_staging}.[/]")
    console.print(f"Run [cyan]'content-ai review list'[/] to inspect drafts.")


@video_app.command("cut")
def video_cut(
    input_video: str = typer.Option(..., "--input", "-i", help="Raw input talking-head video"),
    output_mp4: Optional[str] = typer.Option(None, "--output", "-o", help="Processed video path"),
    silence_threshold: float = typer.Option(0.28, "--silence", "-s", help="Silence duration cutoff (default: 0.28s)")
):
    """Surgically trims dead pauses and injects alternating 1.0x / 1.20x camera punch-ins."""
    in_p = Path(input_video).resolve()
    if not in_p.exists():
        console.print(f"[red]Input video '{input_video}' does not exist.[/]")
        raise typer.Exit(code=1)

    out_p = output_mp4 or str(settings.staged_dir / f"onetake_{in_p.stem}.mp4")
    console.print(f"[bold cyan]Executing OneTake smart jump-cutter on {in_p.name}...[/]")
    factory = UniversalVideoFactory()
    final_p = factory.jumpcut_and_punch_in(str(in_p), out_p, silence_thresh_sec=silence_threshold)
    console.print(f"[bold green]Punch-in cut complete:[/] {final_p}")


@video_app.command("bento")
def video_bento(
    clips: List[str] = typer.Option(..., "--clip", "-c", help="2 to 4 video clip paths"),
    output_mp4: Optional[str] = typer.Option(None, "--output", "-o", help="Target output MP4 path"),
    duration: float = typer.Option(4.0, "--duration", "-d", help="Mosaic duration in seconds")
):
    """Assembles 2, 3, or 4 simultaneous video feeds into a 9:16 Bento Box mosaic."""
    if len(clips) < 2 or len(clips) > 4:
        console.print("[red]Bento Box mosaic requires between 2 and 4 input clips.[/]")
        raise typer.Exit(code=1)

    out_p = output_mp4 or str(settings.staged_dir / "bento_mosaic.mp4")
    console.print(f"[bold cyan]Rendering {len(clips)}-panel Bento Box mosaic...[/]")
    factory = UniversalVideoFactory()
    final_p = factory.render_bento_mosaic(clips=clips, output_mp4_path=out_p, duration=duration)
    console.print(f"[bold green]Bento mosaic complete:[/] {final_p}")


@video_app.command("grade")
def video_grade(
    input_video: str = typer.Option(..., "--input", "-i", help="Input video to color grade"),
    style: str = typer.Option("aura_obsidian", "--style", "-s", help="aura_obsidian, cyberpunk_neon, 90s_anime, noir_gold, vintage_8mm, golden_hour, clean_creator"),
    output_mp4: Optional[str] = typer.Option(None, "--output", "-o", help="Graded video output path")
):
    """Applies zero-token cinematic LUT color grading to video."""
    in_p = Path(input_video).resolve()
    if not in_p.exists():
        console.print(f"[red]Input video '{input_video}' does not exist.[/]")
        raise typer.Exit(code=1)

    out_p = output_mp4 or str(settings.staged_dir / f"graded_{style}_{in_p.name}")
    console.print(f"[bold cyan]Applying '{style}' color grade...[/]")
    factory = UniversalVideoFactory()
    final_p = factory.apply_cinematic_grade(str(in_p), out_p, style_name=style)
    console.print(f"[bold green]Color grading complete:[/] {final_p}")


@video_app.command("direct")
def video_direct(
    brief: str = typer.Option(..., "--brief", "-b", help="Creative brief for direct-response reel"),
    input_video: Optional[str] = typer.Option(None, "--input", "-i", help="Optional source footage"),
    output_mp4: Optional[str] = typer.Option(None, "--output", "-o", help="Target output MP4 path"),
    duration: float = typer.Option(18.0, "--duration", "-d", help="Target duration in seconds"),
    style: Optional[str] = typer.Option(None, "--style", "-s", help="Optional cinematic film style")
):
    """Directs and renders an algorithmic 5-phase direct-response reel from brief."""
    out_p = output_mp4 or str(settings.staged_dir / "direct_reel.mp4")
    console.print(f"[bold cyan]Planning and directing 5-phase reel for brief: '{brief}'...[/]")
    factory = UniversalVideoFactory()
    res = factory.render_direct_response_reel(
        brief=brief,
        output_mp4_path=out_p,
        source_footage=input_video,
        duration=duration,
        film_style=style
    )
    console.print(f"[bold green]Reel rendering complete:[/] {res['video_path']}")


@video_app.command("export-nle")
def video_export_nle(
    manifest_path: str = typer.Option("./storage/staged/batch_manifest.json", "--manifest", "-m"),
    format_type: str = typer.Option("edl", "--format", "-f", help="edl (CMX 3600) or fcpxml (Apple Final Cut Pro)"),
    output_file: Optional[str] = typer.Option(None, "--output", "-o")
):
    """Exports staged reel timeline into CMX 3600 EDL or Apple FCPXML for DaVinci Resolve & Premiere Pro."""
    m_p = Path(manifest_path).resolve()
    if not m_p.exists():
        console.print(f"[red]Manifest file not found: {m_p}[/]")
        raise typer.Exit(code=1)

    gate = ReviewGate(str(m_p))
    scenes = [
        {"id": r.id, "name": r.title, "duration": r.duration_seconds, "start": i * 3.0}
        for i, r in enumerate(gate.manifest.reels)
    ]
    ir = {"title": "ContentAI_Batch", "scenes": scenes, "settings": {"fps": 30}}

    from content_ai.creative.timeline_export import NLETimelineExporter
    out_dest = output_file or str(m_p.parent / f"timeline.{format_type.lower()}")

    if format_type.lower() == "fcpxml":
        res = NLETimelineExporter.export_fcpxml(ir, output_fcpxml_path=out_dest)
    else:
        res = NLETimelineExporter.export_cmx3600_edl(ir, output_edl_path=out_dest)

    console.print(f"[bold green]Timeline exported ({format_type.upper()}):[/] {res}")


# =========================================================================
# Image Generation Commands
# =========================================================================

@image_app.command("create")
def image_create(
    prompt: str = typer.Option(..., "--prompt", "-p", help="Visual image prompt description"),
    format_type: str = typer.Option("4:5", "--format", "-f", help="1:1, 4:5, 9:16, 16:9, 3:1, 4:1"),
    headline: Optional[str] = typer.Option(None, "--headline", "-H", help="Upper headline typography"),
    subheading: Optional[str] = typer.Option(None, "--subheading", "-S", help="Subheading typography"),
    badge: Optional[str] = typer.Option(None, "--badge", "-b", help="Tag badge text (e.g. VIRAL GUIDE)"),
    author: Optional[str] = typer.Option(None, "--author", "-a", help="Author watermark handle"),
    style: str = typer.Option("photorealistic", "--style", "-s", help="Visual style"),
    provider: str = typer.Option("public_ai", "--provider", help="public_ai, dalle, together_flux"),
    output: Optional[str] = typer.Option(None, "--output", "-o", help="Target output PNG path")
):
    """Generates an aesthetic feed graphic or banner with automated luxury typography."""
    console.print(f"[bold cyan]Generating {format_type} social image...[/]")
    fmt = SocialPostFormat(format_type)
    req = SocialImageRequest(
        prompt=prompt,
        format_type=fmt,
        style=style,
        headline_text=headline,
        subheading_text=subheading,
        badge_text=badge,
        author_handle=author,
        provider_preference=provider
    )
    engine = SocialImageEngine()
    res = engine.generate_post_image(req, output_png_path=output)
    console.print(f"[bold green]Image generated successfully:[/] {res.image_path}")
    console.print(f"[dim]Provider:[/] {res.provider} | [dim]Dimensions:[/] {res.width}x{res.height}")


# =========================================================================
# Carousel Studio Commands
# =========================================================================

@carousel_app.command("create")
def carousel_create(
    topic: str = typer.Option(..., "--topic", "-t", help="Topic or subject for the carousel"),
    slides: int = typer.Option(5, "--slides", "-n", help="Number of slides to generate (3 to 10)"),
    aspect: str = typer.Option("4:5", "--aspect", "-a", help="1:1 (square) or 4:5 (portrait)"),
    author: str = typer.Option("@creator", "--author", help="Author handle"),
    name: str = typer.Option("Creator", "--name", help="Author display name"),
    pdf: bool = typer.Option(True, "--pdf/--no-pdf", help="Compile multi-page PDF for LinkedIn"),
    output_dir: Optional[str] = typer.Option(None, "--output-dir", "-o", help="Directory to save slides and PDF")
):
    """Generates a cohesive multi-slide carousel deck with continuous swipe bridges and LinkedIn PDF."""
    console.print(f"[bold cyan]Drafting {slides}-slide carousel for topic:[/] '{topic}'...")
    ar = CarouselAspectRatio(aspect)
    project = CarouselBuilder.create_project_outline(
        topic=topic,
        num_slides=slides,
        aspect_ratio=ar,
        author_handle=author,
        author_name=name
    )
    result = CarouselBuilder.render_carousel_deck(
        project=project,
        output_dir=output_dir,
        generate_pdf=pdf
    )

    console.print(f"[bold green]Successfully rendered {result['total_slides']} carousel slides at:[/] {result['output_directory']}")
    if result.get("pdf_document"):
        console.print(f"[bold green]LinkedIn Document PDF compiled:[/] {result['pdf_document']}")


# =========================================================================
# Thumbnail & Cover Commands
# =========================================================================

@thumbnail_app.command("create")
def thumbnail_create(
    video: Optional[str] = typer.Option(None, "--video", "-v", help="Source video to extract frame from"),
    bg_image: Optional[str] = typer.Option(None, "--bg-image", help="Optional static background image"),
    title: str = typer.Option("WATCH NOW", "--title", "-t", help="High-contrast title hook"),
    subtitle: Optional[str] = typer.Option(None, "--subtitle", help="Secondary supporting hook text"),
    badge: str = typer.Option("NEW SECRET", "--badge", "-b", help="Upper badge tag"),
    format_type: str = typer.Option("9:16", "--format", "-f", help="9:16 (Reel/Short), 16:9 (YouTube), 4:5 (Preview)"),
    timestamp: float = typer.Option(1.0, "--timestamp", "-s", help="Frame extraction timestamp in seconds"),
    output: Optional[str] = typer.Option(None, "--output", "-o", help="Target output PNG path")
):
    """Creates a high-CTR video thumbnail or reel cover centered for Instagram grid safe zones."""
    fmt = ThumbnailFormat(format_type)
    spec = ThumbnailSpec(
        video_path=video,
        background_image_path=bg_image,
        timestamp_sec=timestamp,
        title_hook=title,
        subtitle_text=subtitle,
        badge_text=badge,
        format_type=fmt,
        output_png_path=output
    )
    console.print(f"[bold cyan]Synthesizing {format_type} thumbnail...[/]")
    res_path = ThumbnailGenerator.generate_thumbnail(spec)
    console.print(f"[bold green]Thumbnail created successfully:[/] {res_path}")


# =========================================================================
# Review & Publishing Commands
# =========================================================================

@review_app.command("stage")
def review_stage(
    video: str = typer.Option(..., "--video", "-v", help="Path to rendered MP4 file"),
    title: str = typer.Option(..., "--title", "-t", help="Reel/Short title"),
    caption: str = typer.Option("", "--caption", "-c", help="Post description / caption"),
    hashtags: str = typer.Option("#roblox,#shorts,#gaming", "--hashtags", help="Comma-separated hashtags"),
    platforms: str = typer.Option("youtube_shorts,instagram", "--platforms", "-p", help="Comma-separated target platforms"),
    manifest_path: str = typer.Option("./storage/staged/batch_manifest.json", "--manifest", "-m"),
):
    """Stages a rendered reel into the review manifest as PENDING_REVIEW."""
    v_p = Path(video).resolve()
    if not v_p.exists():
        console.print(f"[red]Video not found: {v_p}[/]")
        raise typer.Exit(code=1)
    m_p = Path(manifest_path).resolve()
    m_p.parent.mkdir(parents=True, exist_ok=True)
    if m_p.exists():
        gate = ReviewGate(str(m_p))
        manifest = gate.manifest
    else:
        manifest = BatchManifest(batch_id="channel1_batch", total_reels=0, staging_directory=str(m_p.parent), reels=[])

    reel_id = v_p.stem
    tag_list = [h.strip() for h in hashtags.split(",") if h.strip()]
    plt_list = [p.strip() for p in platforms.split(",") if p.strip()]
    entry = StagedReelIR(
        id=reel_id,
        title=title,
        format_type="brookhaven_machinima",
        video_path=str(v_p),
        caption=caption or title,
        hashtags=tag_list,
        target_platforms=plt_list,
        status=ReelStatus.PENDING_REVIEW,
    )
    manifest.reels = [r for r in manifest.reels if r.id != reel_id] + [entry]
    manifest.total_reels = len(manifest.reels)
    m_p.write_text(manifest.model_dump_json(indent=2), encoding="utf-8")
    console.print(f"[bold green]Staged '{reel_id}' as PENDING_REVIEW in:[/] [cyan]{m_p}[/]")


@review_app.command("list")
def review_list(manifest_path: str = typer.Option("./storage/staged/batch_manifest.json", "--manifest", "-m")):
    """Lists staged reels awaiting review."""
    m_p = Path(manifest_path).resolve()
    if not m_p.exists():
        console.print(f"[yellow]No batch manifest found at {m_p}. Run 'content-ai video batch' first.[/]")
        return

    gate = ReviewGate(str(m_p))
    summary = gate.get_summary()

    table = Table(title="Staged Reels Pending Review")
    table.add_column("Reel ID", style="cyan")
    table.add_column("Title", style="bold")
    table.add_column("Format")
    table.add_column("Duration")
    table.add_column("Status")
    table.add_column("Video File")

    for r in summary:
        col = "green" if r["status"] == "APPROVED" else ("yellow" if r["status"] == "PENDING_REVIEW" else "red")
        table.add_row(r["id"], r["title"], r["format"], r["duration"], f"[{col}]{r['status']}[/]", r["video"])

    console.print(table)


@review_app.command("approve")
def review_approve(
    reel_ids: List[str] = typer.Argument(None, help="Reel IDs to approve (leave empty for --all)"),
    approve_all: bool = typer.Option(False, "--all", "-a", help="Approve all pending reels"),
    manifest_path: str = typer.Option("./storage/staged/batch_manifest.json", "--manifest", "-m")
):
    """Approves staged reels for publishing."""
    gate = ReviewGate(manifest_path)
    target = None if approve_all else reel_ids
    approved = gate.approve(target)
    console.print(f"[bold green]Approved {len(approved)} reels:[/] {', '.join(approved)}")


@review_app.command("reject")
def review_reject(
    reel_ids: List[str] = typer.Argument(..., help="Reel IDs to reject"),
    reason: str = typer.Option("Creator rejected", "--reason", "-r"),
    manifest_path: str = typer.Option("./storage/staged/batch_manifest.json", "--manifest", "-m")
):
    """Rejects staged reels."""
    gate = ReviewGate(manifest_path)
    rejected = gate.reject(reel_ids, reason)
    console.print(f"[bold red]Rejected {len(rejected)} reels:[/] {', '.join(rejected)}")


# =========================================================================
# Graphify Commands (Ponytail Token Optimizer & AST Knowledge Graph)
# =========================================================================

@graphify_app.command("build")
def graphify_build():
    """Generates the codebase AST knowledge graph under .planning/graphs/."""
    from content_ai.intelligence.graphify import CodebaseGraphBuilder
    builder = CodebaseGraphBuilder()
    json_path, md_path = builder.save()
    console.print(f"[bold green]Knowledge Graph generated successfully![/]")
    console.print(f"  - Graph JSON: [cyan]{json_path}[/]")
    console.print(f"  - Knowledge Graph Doc: [cyan]{md_path}[/]")


@graphify_app.command("query")
def graphify_query(term: str = typer.Argument(..., help="Symbol, class, or function to query")):
    """Queries symbols, dependencies, and calls with minimal token footprint (<500 tokens)."""
    from content_ai.intelligence.graphify import CodebaseGraphBuilder
    builder = CodebaseGraphBuilder()
    builder.build()
    res = builder.query(term)
    if not res["results"]:
        console.print(f"[yellow]No symbols found matching '{term}'.[/]")
        return
    console.print(f"[bold cyan]Found {res['match_count']} matching symbols for '{term}':[/]\n")
    for item in res["results"]:
        console.print(f"[bold green]{item['type'].upper()}:[/] [bold white]{item['id']}[/] (Line {item.get('lineno')})")
        if item.get("docstring"):
            console.print(f"  [italic dim]{item['docstring'][:120]}...[/]")
        if item.get("methods"):
            console.print(f"  Methods: [cyan]{', '.join(item['methods'])}[/]")
        if item.get("args"):
            console.print(f"  Args: [dim]{', '.join(item['args'])}[/]")
        if item.get("calls"):
            console.print(f"  Calls: [magenta]{', '.join(item['calls'][:6])}[/]")
        console.print()


@graphify_app.command("status")
def graphify_status():
    """Displays knowledge graph metrics, node counts, and token footprints."""
    from content_ai.intelligence.graphify import CodebaseGraphBuilder
    builder = CodebaseGraphBuilder()
    data = builder.build()
    stats = data["stats"]

    table = Table(title="ContentAI Knowledge Graph & Token Metrics")
    table.add_column("Subsystem", style="cyan")
    table.add_column("Files", justify="right")
    table.add_column("LOC", justify="right")
    table.add_column("Tokens", justify="right", style="green")
    table.add_column("Classes", justify="right")
    table.add_column("Functions", justify="right")

    for sub, m in sorted(stats["subsystems"].items(), key=lambda x: x[1]["tokens"], reverse=True):
        table.add_row(sub, str(m["files"]), f"{m['loc']:,}", f"{m['tokens']:,}", str(m["classes"]), str(m["functions"]))

    console.print(table)
    console.print(f"[bold]Total LOC:[/] {stats['total_loc']:,} | [bold]Total Estimated Tokens:[/] ~{stats['total_tokens']:,}")
    console.print(f"[bold]Total Graph Nodes:[/] {stats['total_nodes']:,} | [bold]Total Edges:[/] {stats['total_edges']:,}")


@graphify_app.command("audit")
def graphify_audit():
    """Audits codebase through the Ponytail lens to identify token bloat and refactoring candidates."""
    from content_ai.intelligence.graphify import CodebaseGraphBuilder
    builder = CodebaseGraphBuilder()
    audit_data = builder.token_audit()
    console.print(f"[bold]Ponytail Verdict:[/] [green]{audit_data['ponytail_verdict']}[/]")
    console.print(f"[bold]Total Files Scanned:[/] {audit_data['total_files']} ({audit_data['total_tokens']:,} tokens)\n")
    if audit_data["high_context_burden_files"]:
        console.print("[yellow]High Context Burden Files (>350 LOC / >3500 Tokens):[/]")
        for item in audit_data["high_context_burden_files"]:
            console.print(f"  - [cyan]{item['file']}[/]: {item['loc']} LOC (~{item['tokens']:,} tokens) -> [dim]{item['recommendation']}[/]")


# =========================================================================
# Ingest Commands (yt-dlp Pipeline)
# =========================================================================

@ingest_app.command("audio")
def ingest_audio(
    url: str = typer.Argument(..., help="YouTube/TikTok/SoundCloud/Direct audio URL"),
    name: Optional[str] = typer.Option(None, "--name", "-n", help="Target output base name")
):
    """Downloads audio track directly into storage/music/."""
    from content_ai.creation.ingestion import MediaIngestionPipeline
    pipeline = MediaIngestionPipeline()
    res = pipeline.download_audio(url, output_name=name)
    if res["status"] == "SUCCESS":
        console.print(f"[bold green]Audio downloaded successfully:[/] [cyan]{res['path']}[/] (via {res['method']})")
    else:
        console.print(f"[bold red]Download failed:[/] {res.get('error')}")


@ingest_app.command("video")
def ingest_video(
    url: str = typer.Argument(..., help="YouTube/TikTok/Reels video URL"),
    name: Optional[str] = typer.Option(None, "--name", "-n", help="Target output base name")
):
    """Downloads reference video or B-roll directly into storage/content/."""
    from content_ai.creation.ingestion import MediaIngestionPipeline
    pipeline = MediaIngestionPipeline()
    res = pipeline.download_video(url, output_name=name)
    if res["status"] == "SUCCESS":
        console.print(f"[bold green]Video downloaded successfully:[/] [cyan]{res['path']}[/] (via {res['method']})")
    else:
        console.print(f"[bold red]Download failed:[/] {res.get('error')}")


# =========================================================================
# Hook & SEO Commands (Instagram Agent Skills & Claude SEO)
# =========================================================================

@hook_app.command("score")
def hook_score(
    text: str = typer.Argument(..., help="Title hook headline or opening sentence to evaluate")
):
    """Evaluates hook retention score (0-10), viral archetype, and drop-off prediction."""
    from content_ai.intelligence.hook_scorer import ViralHookScorer
    scorer = ViralHookScorer()
    report = scorer.score_hook(text)

    score_color = "green" if report["retention_score"] >= 7.5 else ("yellow" if report["retention_score"] >= 6.0 else "red")
    console.print(f"[bold]Hook:[/] [white]{report['hook']}[/]")
    console.print(f"[bold]Retention Score:[/] [{score_color}]{report['retention_score']} / 10.0[/] ({report['archetype_name']})")
    console.print(f"[bold]Predicted 3s Drop-off:[/] [cyan]{report['estimated_dropoff_3s']}[/]")
    console.print(f"[bold]Passes Gauntlet:[/] [{'green]YES' if report['passed_gauntlet'] else 'red]NO'}[/]")

    if report["recommendations"]:
        console.print("\n[bold yellow]Optimization Recommendations:[/]")
        for rec in report["recommendations"]:
            console.print(f"  - {rec}")


@hook_app.command("seo")
def hook_seo(
    text: str = typer.Argument(..., help="Title hook to generate algorithmic description for"),
    topic: str = typer.Option("ai_tools", "--topic", "-t"),
    platform: str = typer.Option("instagram", "--platform", "-p", help="instagram, tiktok, or youtube")
):
    """Generates platform-tailored algorithmic captions, hashtags, and keywords."""
    from content_ai.intelligence.hook_scorer import ViralHookScorer
    scorer = ViralHookScorer()
    res = scorer.generate_seo_metadata(text, topic=topic, platform=platform)
    console.print(f"[bold green]Algorithmic SEO Package ({platform.upper()}):[/]\n")
    console.print(f"[bold cyan]SEO Title:[/] {res['seo_title']}")
    console.print(f"\n[bold cyan]Description & Hashtags:[/]\n{res['description']}")


@hook_app.command("dm-funnel")
def hook_dm_funnel(
    topic: str = typer.Argument(..., help="Topic or niche (e.g. 'claude', 'marketing', 'motion', 'ai')"),
    keyword: Optional[str] = typer.Option(None, "--keyword", "-k", help="Custom uppercase keyword trigger"),
    asset: Optional[str] = typer.Option(None, "--asset", "-a", help="Lead magnet name delivered in DM")
):
    """Generates a high-converting ManyChat DM automation funnel (Spoken CTA + Pill + Caption)."""
    from content_ai.intelligence.dm_funnel import DMFunnelGenerator
    gen = DMFunnelGenerator()
    pkg = gen.generate(topic=topic, custom_keyword=keyword, custom_asset=asset)
    console.print(f"[bold green]DM Automation Trigger Generated:[/] [bold yellow]{pkg.keyword}[/]\n")
    console.print(f"[bold cyan]1. In-Video Spoken CTA (Last 4s):[/]\n  \"{pkg.spoken_cta}\"")
    console.print(f"\n[bold cyan]2. Kinetic Pill Graphic Text:[/] {pkg.pill_text}")
    console.print(f"   Coordinates: ({pkg.pill_overlay_box['x1']}, {pkg.pill_overlay_box['y1']}) -> ({pkg.pill_overlay_box['x2']}, {pkg.pill_overlay_box['y2']})")
    console.print(f"\n[bold cyan]3. High-Converting Caption (First Line):[/]\n  {pkg.caption_first_line}")


# =========================================================================
# Video Retake Scrubber & Safe-Zone Commands
# =========================================================================

@video_app.command("scrub-retakes")
def video_scrub_retakes(
    transcript_file: str = typer.Argument(..., help="Path to JSON file containing transcript segments [{'text', 'start', 'end'}]")
):
    """Detects and eliminates aborted takes and stuttered speech restarts."""
    from content_ai.creative.retake_scrubber import RetakeScrubber
    p = Path(transcript_file)
    if not p.exists():
        console.print(f"[bold red]File not found:[/] {transcript_file}")
        return

    segments = json.loads(p.read_text(encoding="utf-8"))
    scrubber = RetakeScrubber()
    report = scrubber.scrub_transcript(segments)

    console.print(f"[bold green]Scrubber Analysis Complete:[/]")
    console.print(f"  - Total Takes: {report.total_takes}")
    console.print(f"  - Discarded Botched Takes: [bold red]{report.discarded_takes}[/]")
    console.print(f"  - Retained Clean Takes: [bold green]{report.retained_takes}[/]")
    console.print(f"  - Saved Dead Air / Stutter Duration: [cyan]{report.saved_duration_sec}s[/]")
    console.print(f"  - Clean Intervals Kept: {len(report.retained_timeline)}")


@video_app.command("safezone-lint")
def video_safezone_lint(
    x1: int = typer.Argument(..., help="Left coordinate x1"),
    y1: int = typer.Argument(..., help="Top coordinate y1"),
    x2: int = typer.Argument(..., help="Right coordinate x2"),
    y2: int = typer.Argument(..., help="Bottom coordinate y2")
):
    """Lints bounding box coordinates against 1080x1920 mobile safe zones."""
    from content_ai.intelligence.safezone_linter import SafeZoneLinter
    linter = SafeZoneLinter()
    res = linter.lint_box(x1, y1, x2, y2)

    status_str = "[bold green]PASSED[/]" if res.passed else "[bold red]FAILED DANGER ZONES[/]"
    console.print(f"Safe-Zone Compliance: {status_str} (Occlusion Risk: {res.occlusion_risk_score * 100:.0f}%)")
    if res.violations:
        console.print("[yellow]Violations Detected:[/]")
        for v in res.violations:
            console.print(f"  - {v}")
        console.print(f"[bold green]Auto-Corrected Safe Box:[/] {res.corrected_box}")


@video_app.command("audit-loop")
def video_audit_loop(
    opening: str = typer.Argument(..., help="Opening hook sentence"),
    closing: str = typer.Argument(..., help="Closing video sentence")
):
    """Audits seamless audio/script looping between conclusion and hook."""
    from content_ai.creative.loop_synthesizer import SeamlessLoopSynthesizer
    synth = SeamlessLoopSynthesizer()
    rep = synth.audit_loop(opening, closing)

    score_color = "green" if rep.is_seamless else "yellow"
    console.print(f"[bold]Loop Score:[/] [{score_color}]{rep.loop_score} / 10.0[/] ({rep.transition_type})")
    console.print(f"[bold]Seamless Infinity Loop:[/] [{'green]YES' if rep.is_seamless else 'red]NO'}[/]")
    if rep.recommended_bridge:
        console.print(f"[bold cyan]Recommended Bridge:[/] {rep.recommended_bridge}")





# =========================================================================
# Meme Generator & Reaction Cutaways Commands
# =========================================================================

@meme_app.command("list")
def meme_list():
    """Lists all available reaction meme archetypes with trigger keywords and SFX."""
    from content_ai.creation.meme_generator import MemeArchetypeCatalog
    archetypes = MemeArchetypeCatalog.list_archetypes()

    table = Table(title="Available Reaction Meme Archetypes")
    table.add_column("ID", style="cyan")
    table.add_column("Name", style="bold green")
    table.add_column("Category", style="magenta")
    table.add_column("Recommended SFX", style="yellow")
    table.add_column("Default Caption")

    for arc in archetypes:
        table.add_row(arc["id"], arc["name"], arc["category"], arc["recommended_sfx"], arc["default_caption"])

    console.print(table)


@meme_app.command("suggest")
def meme_suggest(
    text: str = typer.Argument(..., help="Script line, scenario, or blunder description to match")
):
    """Suggests the best reaction meme archetype and audio SFX for a narrative moment."""
    from content_ai.creation.meme_generator import MemeArchetypeCatalog
    match = MemeArchetypeCatalog.match_transcript_text(text)

    if not match:
        console.print("[yellow]No specific meme match found. Defaulting to 'wait_what'.[/]")
        return

    console.print(f"[bold green]Suggested Reaction Meme:[/] [cyan]{match['name']}[/] ({match['category']})")
    console.print(f"  - Recommended SFX: [yellow]{match['recommended_sfx']}[/]")
    console.print(f"  - Default Caption: [bold]{match['default_caption']}[/]")
    console.print(f"  - Cutaway Duration: [cyan]{match['duration']}s[/]")
    if match.get("matched_triggers"):
        console.print(f"  - Matched Trigger Words: [magenta]{', '.join(match['matched_triggers'])}[/]")


@meme_app.command("card")
def meme_create_card(
    caption: str = typer.Option("WAIT... WHAT?! 💀", "--caption", "-c", help="Meme caption text"),
    archetype: str = typer.Option("wait_what", "--archetype", "-a", help="Archetype ID"),
    image: Optional[str] = typer.Option(None, "--image", "-i", help="Optional reaction media image"),
    output: str = typer.Option("./storage/content/meme_card.png", "--output", "-o", help="Output PNG path"),
    theme: str = typer.Option("dark", "--theme", "-t", help="dark or light")
):
    """Renders a 9:16 safe-zone compliant vertical meme card."""
    from content_ai.creation.meme_generator import MemePlateGenerator
    out = MemePlateGenerator.create_meme_card(
        caption_text=caption,
        output_path=output,
        media_image_path=image,
        archetype_id=archetype,
        card_theme=theme
    )
    console.print(f"[bold green]Generated 9:16 Meme Card:[/] [cyan]{out}[/]")


@meme_app.command("sticker")
def meme_create_sticker(
    text: str = typer.Option("WAIT WHAT?!", "--text", "-t", help="Reaction sticker text"),
    archetype: str = typer.Option("wait_what", "--archetype", "-a", help="Archetype ID"),
    output: str = typer.Option("./storage/content/reaction_sticker.png", "--output", "-o", help="Output PNG path")
):
    """Renders a compact, transparent PNG reaction badge for corner overlay in reels."""
    from content_ai.creation.meme_generator import MemePlateGenerator
    out = MemePlateGenerator.create_reaction_sticker(
        text=text,
        output_path=output,
        archetype_id=archetype
    )
    console.print(f"[bold green]Generated Reaction Sticker:[/] [cyan]{out}[/]")


@meme_app.command("cutaway")
def meme_inject_cutaway(
    video: str = typer.Option(..., "--video", "-v", help="Source video MP4 path"),
    meme: str = typer.Option(..., "--meme", "-m", help="Meme reaction video MP4 path"),
    timestamp: float = typer.Option(..., "--time", "-t", help="Cut timestamp in seconds"),
    output: str = typer.Option(..., "--output", "-o", help="Output MP4 path"),
    duration: float = typer.Option(1.2, "--duration", "-d", help="Meme clip duration in seconds")
):
    """Surgically slices a reaction meme cutaway into the video timeline."""
    from content_ai.creation.meme_generator import VideoMemeInjector
    res = VideoMemeInjector.inject_cutaway_clip(
        source_video_path=video,
        meme_clip_path=meme,
        cut_timestamp_sec=timestamp,
        output_video_path=output,
        meme_duration_sec=duration
    )
    if res["status"] == "SUCCESS":
        console.print(f"[bold green]Injected Meme Cutaway:[/] [cyan]{res['output_path']}[/] at {timestamp}s")
    else:
        console.print(f"[bold red]Cutaway Injection Failed:[/] {res.get('error')}")


@app.command("publish")
def publish_approved(
    manifest_path: str = typer.Option("./storage/staged/batch_manifest.json", "--manifest", "-m"),
    privacy: str = typer.Option("private", "--privacy", help="YouTube privacy status: private, unlisted, public"),
):
    """Publishes all APPROVED reels to active social accounts."""
    gate = ReviewGate(manifest_path)
    approved_reels = gate.get_approved_reels()

    if not approved_reels:
        console.print("[yellow]No reels marked as APPROVED in manifest. Run 'content-ai review approve' first.[/]")
        return

    dispatcher = PublisherDispatcher()
    console.print(f"[bold cyan]Publishing {len(approved_reels)} approved reels...[/]")

    for r in approved_reels:
        res = dispatcher.publish_reel(r, options={"privacy_status": privacy})
        console.print(f"Reel [cyan]{r.id}[/]:")
        for item in res["results"]:
            status = item.get("status")
            detail = item.get("permalink") or item.get("error") or item.get("reason") or ""
            console.print(f"  - {item.get('platform')}: {status} {detail}")
    gate._save()

    console.print("[bold green]Publishing execution complete![/]")


@app.command("serve")
def start_server(
    host: str = typer.Option("127.0.0.1", "--host", "-h"),
    port: int = typer.Option(8100, "--port", "-p")
):
    """Starts the FastAPI REST server for ContentAI."""
    console.print(f"[bold green]Starting ContentAI Server at http://{host}:{port}...[/]")
    uvicorn.run("app:app", host=host, port=port, reload=True)


# =========================================================================
# Universal AI Sound Effects Engine CLI Commands
# =========================================================================

@sfx_app.command("bootstrap")
def sfx_bootstrap():
    """Populate assets/audio/ library with foley, ambience, and existing project SFX."""
    from content_ai.sfx_engine.pipeline import UniversalSoundEngine
    eng = UniversalSoundEngine()
    total = eng.bootstrap_library()
    console.print(f"[bold green]SFX library ready:[/] {total} assets cataloged in [cyan]{eng.asset_manager.root_dir}[/]")


@sfx_app.command("list")
def sfx_list(
    query: str = typer.Option("", "--query", "-q", help="Keyword filter"),
    category: Optional[str] = typer.Option(None, "--category", "-c"),
):
    """List or search assets in the centralized SFX library."""
    from content_ai.sfx_engine.asset_manager import SFXAssetManager
    mgr = SFXAssetManager()
    items = mgr.search(query, category=category)
    table = Table(title=f"SFX Assets ({len(items)})")
    table.add_column("ID", style="cyan")
    table.add_column("Name")
    table.add_column("Category", style="magenta")
    table.add_column("Mood", style="yellow")
    table.add_column("Dur", justify="right")
    for a in items[:50]:
        table.add_row(a.id, a.name, a.category, a.mood, f"{a.duration:.2f}s")
    console.print(table)


@sfx_app.command("extract")
def sfx_extract(
    source: str = typer.Argument(..., help="Path to multi-SFX compilation audio file"),
    prefix: Optional[str] = typer.Option(None, "--prefix", "-p"),
):
    """Automatically detect, extract, fade, normalize, classify, and catalog SFX from a compilation."""
    from content_ai.sfx_engine.pipeline import UniversalSoundEngine
    eng = UniversalSoundEngine()
    events = eng.extractor.extract_from_file(source, name_prefix=prefix)
    console.print(f"[bold green]Extracted {len(events)} SFX events:[/]")
    for ev in events:
        console.print(f"  - {ev.event_id}: {ev.start_sec}s -> {ev.end_sec}s ({ev.suggested_category}/{ev.suggested_mood}) -> {ev.file_path}")


@sfx_app.command("enhance")
def sfx_enhance(
    video: str = typer.Argument(..., help="Input video path"),
    output: Optional[str] = typer.Option(None, "--output", "-o"),
    storyboard: Optional[str] = typer.Option(None, "--storyboard", "-s"),
    music: Optional[str] = typer.Option(None, "--music", "-m"),
):
    """Run full 6-layer Universal AI Sound Effects Engine on a video without altering visuals."""
    from content_ai.sfx_engine.pipeline import UniversalSoundEngine
    eng = UniversalSoundEngine()
    src_p = Path(video)
    out_p = Path(output) if output else src_p.with_name(f"{src_p.stem}_universal_sfx.mp4")
    res = eng.process_video(src_p, out_p, storyboard_path=storyboard, music_path=music)
    qc = res["qc_report"]
    console.print(f"[bold green]Enhanced video:[/] [cyan]{res['output_video']}[/]")
    console.print(f"  LUFS: {qc['integrated_lufs']} | True Peak: {qc['true_peak_db']} dBFS | Duration Delta: {qc['duration_delta_ms']}ms | QC Passed: {qc['passed']}")


@sfx_app.command("set-transition")
def sfx_set_transition(asset_id: str = typer.Argument(..., help="Asset ID to set as default transition")):
    """Set the centralized default transition sound (default_whoosh.wav)."""
    from content_ai.sfx_engine.transition_engine import TransitionSoundEngine
    tr = TransitionSoundEngine()
    cfg = tr.set_default_transition(asset_id)
    console.print(f"[bold green]Updated default transition:[/] {cfg}")


if __name__ == "__main__":
    app()

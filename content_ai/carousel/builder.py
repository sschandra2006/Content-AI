"""
Master Carousel Deck Builder & Multi-Format Exporter for ContentAI.
Compiles topics and structured specs into complete multi-slide carousels,
exporting individual slide PNGs and LinkedIn document PDFs.
"""
from pathlib import Path
from typing import List, Dict, Any, Optional
from PIL import Image
import logging

from config import settings
from content_ai.carousel.models import (
    CarouselProjectIR, CarouselSlideSpec, CarouselTheme, CarouselAspectRatio, SlideArchetype
)
from content_ai.carousel.renderer import CarouselSlideRenderer

logger = logging.getLogger(__name__)


class CarouselBuilder:
    """Orchestrates multi-slide social carousel rendering and document packaging."""

    @classmethod
    def create_project_outline(
        cls,
        topic: str,
        num_slides: int = 5,
        aspect_ratio: CarouselAspectRatio = CarouselAspectRatio.PORTRAIT_4_5,
        author_handle: str = "@creator",
        author_name: str = "Creator"
    ) -> CarouselProjectIR:
        """Generates a high-retention default carousel outline from a topic."""
        slides: List[CarouselSlideSpec] = []
        target_count = max(2, num_slides)

        # Slide 1: Cover Hook
        slides.append(CarouselSlideSpec(
            slide_number=1,
            archetype=SlideArchetype.COVER,
            tag_badge="VIRAL GUIDE",
            headline=f"How to Master {topic.title()}",
            body_text="Most creators get this completely backwards. Here is the step-by-step blueprint that actually works.",
            callout_box="Takes less than 3 minutes to read",
            author_handle=author_handle
        ))

        # Slide 2: The Problem (if 4 or more slides)
        if target_count >= 4:
            slides.append(CarouselSlideSpec(
                slide_number=2,
                archetype=SlideArchetype.PROBLEM,
                tag_badge="THE CORE PROBLEM",
                headline="Why Traditional Methods Fail",
                body_text="You spend hours manually tweaking settings without a predictable system.",
                bullet_points=[
                    "Wasted hours on trial and error",
                    "Unpredictable reach and flatline views",
                    "Inconsistent visual branding"
                ],
                callout_box="The fix is simpler than you think",
                author_handle=author_handle
            ))

        # Intermediate Step Breakdowns (reserve 1 for outro)
        needed_steps = max(0, target_count - len(slides) - 1)
        for i in range(1, needed_steps + 1):
            slide_num = len(slides) + 1
            slides.append(CarouselSlideSpec(
                slide_number=slide_num,
                archetype=SlideArchetype.STEP_BREAKDOWN,
                tag_badge=f"STEP {i:02d}",
                headline=f"Execute Fundamental Strategy #{i}",
                body_text=f"Focus on high-leverage execution. Do not overcomplicate your workflow at this stage.",
                bullet_points=[
                    f"Action item A: Focus on clarity first",
                    f"Action item B: Remove unnecessary friction",
                    f"Action item C: Measure viewer retention signals"
                ],
                callout_box=f"Pro Tip for Step {i}",
                author_handle=author_handle
            ))

        # Slide Last: Outro CTA
        last_slide_num = len(slides) + 1
        slides.append(CarouselSlideSpec(
            slide_number=last_slide_num,
            archetype=SlideArchetype.OUTRO_CTA,
            tag_badge="NEXT STEPS",
            headline="Save This For Your Next Post",
            body_text="If you found this valuable, share it with another creator and bookmark it so you don't lose it.",
            bullet_points=[
                "Follow for daily actionable creator guides",
                "Leave a comment with your biggest takeaway",
                "Send to a friend who needs to see this"
            ],
            callout_box="Turn on post notifications 🔔",
            author_handle=author_handle,
            show_swipe_indicator=False
        ))

        return CarouselProjectIR(
            id=f"carousel_{abs(hash(topic)) % 100000}",
            topic=topic,
            aspect_ratio=aspect_ratio,
            author_handle=author_handle,
            author_name=author_name,
            slides=slides
        )

    @classmethod
    def render_carousel_deck(
        cls,
        project: CarouselProjectIR,
        output_dir: Optional[str] = None,
        generate_pdf: bool = True
    ) -> Dict[str, Any]:
        """
        Renders all slides to PNG files and optionally compiles a multi-page PDF.
        """
        out_d = Path(output_dir or (settings.staged_dir / project.id)).resolve()
        out_d.mkdir(parents=True, exist_ok=True)

        slide_paths = []
        pil_images = []

        total_slides = len(project.slides)
        for s in project.slides:
            s_out = out_d / f"slide_{s.slide_number:02d}.png"
            rendered_path = CarouselSlideRenderer.render_slide(
                slide=s,
                theme=project.theme,
                aspect_ratio=project.aspect_ratio,
                total_slides=total_slides,
                output_png_path=str(s_out)
            )
            slide_paths.append(rendered_path)
            pil_images.append(Image.open(rendered_path).convert("RGB"))

        pdf_path = None
        if generate_pdf and pil_images:
            pdf_file = out_d / f"{project.id}_linkedin_carousel.pdf"
            pil_images[0].save(
                str(pdf_file),
                "PDF",
                resolution=100.0,
                save_all=True,
                append_images=pil_images[1:]
            )
            pdf_path = str(pdf_file)
            logger.info(f"Compiled multi-page PDF carousel to {pdf_path}")

        return {
            "project_id": project.id,
            "topic": project.topic,
            "aspect_ratio": project.aspect_ratio.value,
            "total_slides": total_slides,
            "output_directory": str(out_d),
            "slide_images": slide_paths,
            "pdf_document": pdf_path
        }

"""
Tests for Extended CLI Subcommands and FastAPI Endpoints in ContentAI.
Validates CLI execution for image, carousel, thumbnail, and their matching REST API endpoints.
"""
import pytest
from typer.testing import CliRunner
from fastapi.testclient import TestClient
from pathlib import Path

from cli import app
from app import app as fastapi_app

runner = CliRunner()
client = TestClient(fastapi_app)


# =========================================================================
# CLI Subcommand Tests
# =========================================================================

def test_cli_image_create(tmp_dir):
    out_img = tmp_dir / "cli_post.png"
    res = runner.invoke(app, [
        "image", "create",
        "--prompt", "Hyperrealistic glowing crystal circuit",
        "--format", "1:1",
        "--headline", "QUANTUM COMPUTE",
        "--badge", "BREAKTHROUGH",
        "--output", str(out_img)
    ])
    assert res.exit_code == 0
    assert "Image generated successfully" in res.stdout
    assert out_img.exists()


def test_cli_carousel_create(tmp_dir):
    out_dir = tmp_dir / "cli_carousel"
    res = runner.invoke(app, [
        "carousel", "create",
        "--topic", "Viral Video Blueprint",
        "--slides", "3",
        "--aspect", "4:5",
        "--author", "@creatorcli",
        "--output-dir", str(out_dir)
    ])
    assert res.exit_code == 0
    assert "Successfully rendered 3 carousel slides" in res.stdout
    assert "LinkedIn Document PDF compiled" in res.stdout
    assert out_dir.exists()


def test_cli_thumbnail_create(tmp_dir):
    out_thumb = tmp_dir / "cli_thumb.png"
    res = runner.invoke(app, [
        "thumbnail", "create",
        "--title", "CLI RETENTION SECRET",
        "--badge", "MUST SEE",
        "--format", "9:16",
        "--output", str(out_thumb)
    ])
    assert res.exit_code == 0
    assert "Thumbnail created successfully" in res.stdout
    assert out_thumb.exists()


# =========================================================================
# REST API Endpoint Tests
# =========================================================================

def test_api_image_create(tmp_dir):
    out_p = tmp_dir / "api_image.png"
    payload = {
        "prompt": "Luxury cybernetic wristwatch with sapphire glass",
        "format_type": "4:5",
        "headline_text": "SAPPHIRE CHRONO",
        "badge_text": "ELITE",
        "output_png_path": str(out_p)
    }
    response = client.post("/api/v1/image/create", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "SUCCESS"
    assert data["width"] == 1080
    assert data["height"] == 1350
    assert Path(data["image_path"]).exists()


def test_api_image_create_invalid_format():
    response = client.post("/api/v1/image/create", json={
        "prompt": "Test",
        "format_type": "invalid_ratio"
    })
    assert response.status_code == 400


def test_api_carousel_create(tmp_dir):
    out_d = tmp_dir / "api_carousel"
    payload = {
        "topic": "Micro-SaaS In A Weekend",
        "num_slides": 3,
        "aspect_ratio": "4:5",
        "author_handle": "@microfounder",
        "output_dir": str(out_d),
        "generate_pdf": True
    }
    response = client.post("/api/v1/carousel/create", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "SUCCESS"
    assert data["total_slides"] == 3
    assert len(data["slide_images"]) == 3
    assert data["pdf_document"] is not None
    assert Path(data["pdf_document"]).exists()


def test_api_thumbnail_create(tmp_dir):
    out_p = tmp_dir / "api_thumb.png"
    payload = {
        "title_hook": "500K VIEWS SECRET",
        "badge_text": "PROVEN",
        "format_type": "9:16",
        "output_png_path": str(out_p)
    }
    response = client.post("/api/v1/thumbnail/create", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "SUCCESS"
    assert Path(data["thumbnail_path"]).exists()

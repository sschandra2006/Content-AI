# Zero-Cost Production Blueprint: Free AI Video Engines, YouTube Algorithm Rules & Open-Source Stack

**Target Environment:** `F:/social media/content-ai`  
**Focus:** 100% Free / Open-Source Higgsfield Alternatives, Real-World YouTube Shorts Algorithm & Monetization Compliance, Free Music/Audio, and Battle-Tested GitHub Repositories.

---

## Part 1: Free & Open-Source Alternatives to Higgsfield AI

Higgsfield is essentially a cloud wrapper around open foundation models with proprietary UI layers. You can run or access **every core feature of Higgsfield completely free** using open-source models:

| Higgsfield Capability | 100% Free Open-Source Replacement | Core GitHub Repository | Hardware / Deployment Requirements |
| :--- | :--- | :--- | :--- |
| **High-End Text-to-Video & Image-to-Video** *(Seedance / Kling)* | **Wan 2.1** (Alibaba)<br>*(1.3B and 14B models)* | [`Wan-Video/Wan2.1`](https://github.com/Wan-Video/Wan2.1) | • 1.3B runs on 8GB–12GB VRAM.<br>• 14B runs via GGUF/FP8 on 16GB+ VRAM or free Google Colab / HuggingFace Spaces. |
| **Fast Real-Time DiT Video Generation** | **LTX-Video** (Lightricks) | [`Lightricks/LTX-Video`](https://github.com/Lightricks/LTX-Video)<br>[`ComfyUI-LTXVideo`](https://github.com/Lightricks/ComfyUI-LTXVideo) | 12GB–16GB VRAM; ultra-fast generation of cinematic clips and camera pans. |
| **Photorealistic Cinematic B-Roll** *(Soul Cinema)* | **HunyuanVideo** (Tencent) | [`Tencent/HunyuanVideo`](https://github.com/Tencent/HunyuanVideo) | Industry-leading realism; runs quantized GGUF via [`city96/ComfyUI-GGUF`](https://github.com/city96/ComfyUI-GGUF). |
| **Video Reskinning / Stylization** *(Genjutsu Video-to-Video)* | **AnimateDiff-Evolved + ControlNet** | [`Kosinkadink/ComfyUI-AnimateDiff-Evolved`](https://github.com/Kosinkadink/ComfyUI-AnimateDiff-Evolved) | Transforms real gameplay into anime, dark fantasy, or comic book aesthetics. |
| **Camera Movement & Orbit Control** *(DoP)* | **ComfyUI MotionCtrl / CameraCtrl** | [`chaojie/ComfyUI-CameraCtrl-Wrapper`](https://github.com/chaojie/ComfyUI-CameraCtrl-Wrapper) | Programmatic camera trajectory (pans, tilts, dolly zoom). |
| **Character Talking Heads & Avatars** | **LivePortrait** | [`KwaiVGI/LivePortrait`](https://github.com/KwaiVGI/LivePortrait) | Animates any game character portrait driven by an audio track or webcam video. |

### The Free Local Engine: ComfyUI
To orchestrate these free models locally, use **[ComfyUI](https://github.com/comfyanonymous/ComfyUI)**:
* **Cost:** 100% Free, Apache 2.0 license.
* **Why it replaces Higgsfield:** ComfyUI has custom node wrappers for **Wan 2.1**, **HunyuanVideo**, and **LTX-Video**.
* **If you have no local high-end GPU:** You can run ComfyUI and Wan 2.1 on **Google Colab (Free T4 tier)**, **Kaggle Notebooks (30 hrs/week free Dual T4 GPUs)**, or **Lightning AI**.

---

## Part 2: Real-World YouTube Shorts Algorithm & Retention Mechanics

YouTube does not push videos based on keywords or tags alone. The Shorts recommendation engine is governed by two strict metrics evaluated during an initial **2,000 to 5,000 viewer "seed test"**:

```
                       [Video Published]
                               │
                               ▼
               [Phase 1: 2,000–5,000 Seed Test]
                               │
            ┌──────────────────┴──────────────────┐
            ▼                                     ▼
   VVSA < 70% (Swiped Away)              VVSA ≥ 75%–85% (Viewed)
            │                                     │
   [Video Dies at 3k Views]              [Phase 2: APV Evaluation]
                                                  │
                                ┌─────────────────┴─────────────────┐
                                ▼                                   ▼
                       APV < 80% (Drop-off)               APV ≥ 95%–120% (Loop)
                                │                                   │
                       [Cap at 10k–20k Views]             [Viral Push: 100k–1M+ Views]
```

### 1. The Gatekeeper Metric: Viewed vs. Swiped Away (VVSA)
In YouTube Studio, this appears as **"How many chose to view"**:
* **The Threshold:**
  * **$< 70\%$ Viewed:** The algorithm immediately caps distribution.
  * **$75\% - 85\%+$ Viewed:** Triggers distribution to broader non-subscriber feeds.
* **The 1.5-Second Rule:** Viewers decide to swipe within 1.2 to 2.0 seconds.
  * *Never* start with logos, channel intros, silence, or saying "Hey guys".
  * *Always* start mid-action with an immediate visual contrast change and high-contrast bold title hook (e.g., *"This GTA secret was hidden for 11 years"*).

### 2. The Scaling Metric: Average Percentage Viewed (APV)
Once viewers stay, YouTube measures how much of the video they consume:
* **The Target:** For a 30-to-50-second Short, your APV must be **$90\% - 120\%+$**.
* **The Seamless Loop Trick:** Design the final sentence of your script to seamlessly connect to the first sentence:
  * *Ending sentence:* "...and that is the exact reason why..."
  * *First sentence:* "...Rockstar banned this weapon in GTA Online."
  * Viewers replay the first 3 seconds before realizing the video looped, pushing APV over $105\%$.

---

## Part 3: YouTube Partner Program (YPP) Monetization Rules

The biggest hazard for automated channels is being rejected under the **"Reused Content"** or **"Inauthentic / Mass-Produced AI Content"** policy.

### 1. Official YPP Requirements
* **Standard Tier (Ad Revenue):**
  * 1,000 Subscribers **AND**
  * Either **4,000 valid public watch hours** (Long-form) in 12 months **OR** **10 million valid public Shorts views** in 90 days.

### 2. Why Most Automated AI Channels Get Rejected
YouTube’s automated classifiers detect and reject:
1. **Unmodified Gameplay / Stream Reposts:** Taking a Twitch clip or gameplay video and just adding auto-generated subtitles.
2. **Robotic Text-to-Speech over Random B-Roll:** Generic AI voices reading raw Reddit threads or Wikipedia entries over random Minecraft parkour.
3. **Template Mass-Duplication:** Posting 50 videos a week where only the text string changes inside an identical layout.

### 3. How to Pass Monetization with Automated Gaming Content
To qualify for full ad revenue, YouTube guidelines explicitly require **meaningful transformation**:

* **Transformative Commentary:** Your scripts must deliver original critique, lore theory, or hidden mechanics analysis—not simply narrating what is already visible on screen.
* **Dynamic Audio Branding:** Use high-quality neural voices with natural inflection (e.g., Kokoro-TTS or Edge-TTS) rather than monotone robotic voices.
* **Multi-Layer Visual Editing:** Mix genuine recorded gameplay with zooming callout boxes, arrows, split screens, and short AI-generated cinematic hooks.
* **AI Disclosure Compliance:** In YouTube Studio, mark the video as containing altered/synthetic content *only* if photorealistic real-world humans or deepfakes are simulated. Pure video game animation or fictional fantasy does not require the penalty label unless confusingly realistic.

---

## Part 4: The 100% Free Open-Source Software Stack

You do not need paid tools like Buffer, Opus Clip, or ElevenLabs. These active GitHub repositories cover the entire pipeline for free:

```mermaid
flowchart LR
    A[yt-dlp<br>Raw Footage / Clips] --> B[Auto-Editor<br>Silence Stripping]
    C[Kokoro-TTS / Edge-TTS<br>Free Neural Voice] --> D[Faster-Whisper<br>Word Alignment]
    B & D --> E[Remotion / MoviePy<br>Dynamic 9:16 Assembly]
    E --> F[Postiz / Google API<br>Multi-Account Scheduler]
    F --> G[YouTube Shorts / TikTok / Reels]
```

### 1. Free Neural Voice (Zero-Cost ElevenLabs Alternatives)
* **[Kokoro-82M](https://github.com/hexgrad/kokoro) (`pip install kokoro`):**
  * **License:** Apache 2.0 (100% Free for commercial and personal use).
  * **Quality:** An 82-million parameter model that rivals ElevenLabs in natural cadence and expression. Runs locally in seconds on consumer CPUs and GPUs.
* **[Edge-TTS](https://github.com/rany2/edge-tts) (`pip install edge-tts`):**
  * Accesses Microsoft Edge’s natural cloud neural voices (`en-US-ChristopherNeural`, `en-US-GuyNeural`) completely free without any API key or subscription.

### 2. Audio Transcription & Kinetic Subtitles
* **[Faster-Whisper](https://github.com/SYSTRAN/faster-whisper) (`pip install faster-whisper`):**
  * Up to 4x faster than OpenAI Whisper with lower VRAM usage.
  * Outputs millisecond word timestamps (`[{"word": "SECRET", "start": 0.42, "end": 0.85}]`) required for animated karaoke subtitles.

### 3. Video Editing & Programmatic Composition
* **[Remotion](https://github.com/remotion-dev/remotion):**
  * The industry standard for programmatic video generation in React/TypeScript.
  * Supports dynamic text animations, bounce effects, sound effects, split-screens, and automatic 9:16 safe-zone framing.
* **[Auto-Editor](https://github.com/WyattBlue/auto-editor):**
  * Automatically detects and cuts dead air, silences, and low-action frames from long stream VODs or gameplay footage with frame precision.
* **[MoviePy](https://github.com/Zulko/moviepy) / Direct FFmpeg with NVENC:**
  * Fast Python compositing with hardware acceleration (NVIDIA NVENC) already utilized in your `content-ai/creation/` module.

### 4. Copyright-Safe, Monetization-Approved Music & SFX
Never use trending commercial songs from TikTok/Instagram on YouTube Shorts—they will be claimed by Content ID, transferring all ad revenue to the music label.
* **[YouTube Audio Library](https://studio.youtube.com):** 100% free, monetization-guaranteed instrumental tracks and sound effects.
* **[FreePD.com](https://freepd.com):** 100% Public Domain (CC0) cinematic and upbeat tracks with zero attribution required.
* **[Freesound API](https://github.com/g-roma/freesound-python):** Free library of gaming sound effects (whoosh, hitmarkers, bass drops, glitch noises).

### 5. Multi-Account Management & Automated Uploading
* **[Postiz](https://github.com/gitroomhq/postiz-app) (Already in `content-ai`!):**
  * Self-hostable via Docker (`docker compose up -d`).
  * Connects unlimited YouTube, TikTok, and Instagram accounts. Handles OAuth token refreshes and scheduled publishing via its REST API (`content_ai/publishing/postiz.py`).
* **[google-api-python-client](https://github.com/googleapis/google-api-python-client):**
  * Official Google client for YouTube Data API v3. 
  * Allows uploading videos programmatically with custom titles, descriptions, and tags directly to specific channel IDs.
* **[yt-dlp](https://github.com/yt-dlp/yt-dlp):**
  * Downloads copyright-free 4K/60fps gameplay footage or your own stream archives for B-roll splicing.

---

## Part 5: Implementation Plan for `F:/social media/content-ai`

Because your project is already set up in Python, you can integrate this complete free stack directly into your codebase:

```
F:/social media/content-ai/
├── content_ai/
│   ├── audio/
│   │   ├── tts_engine.py      <-- Integrate Kokoro-TTS / Edge-TTS (0 cost)
│   │   └── aligner.py         <-- Faster-Whisper word alignment
│   ├── creation/
│   │   ├── video_factory.py   <-- Existing NVENC multi-format factory
│   │   └── comfyui_client.py  <-- HTTP client to local ComfyUI (Wan 2.1 / LTX)
│   └── publishing/
│       └── postiz.py          <-- Existing multi-account dispatch bridge
└── storage/
    ├── music/                 <-- CC0 tracks from FreePD & YouTube Library
    └── content/gameplay/      <-- Organized 1080p60 gameplay loops
```

### Next Steps to Execute:
1. **Audio:** Add `kokoro` or `edge-tts` to `requirements.txt` to enable free voice generation.
2. **Visuals:** Install **ComfyUI** with the **Wan 2.1** or **LTX-Video** node wrapper to generate 3-second cinematic hook clips on your local GPU (or via free Google Colab).
3. **Publishing:** Launch a local Postiz container (`docker run -p 3000:3000 gitroomhq/postiz-app`) and link your gaming YouTube and TikTok channels to start scheduling posts through `content-ai`.

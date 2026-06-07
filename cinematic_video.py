"""
CINEMATIC MAFIA BOSS VIDEO GENERATOR
=====================================
Requirements:
    pip install moviepy==1.0.3 pillow numpy

Usage:
    1. Place your 4 images in the same folder as this script:
         scene1.jpg  -> sitting in royal chair with cigar
         scene2.jpg  -> at desk, serious face close-up
         scene3.jpg  -> wide desk shot, leaning forward
         scene4.jpg  -> with cat, painting background
    2. (Optional) Place audio files:
         voice.mp3   -> your recorded / ElevenLabs voice
         music.mp3   -> background score (dark cinematic)
    3. Run:  python cinematic_video.py
    4. Output: output_final.mp4
"""

import os
import sys
import numpy as np

# Force working directory to the folder where this script lives
os.chdir(os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageFilter, ImageEnhance, ImageDraw, ImageFont
from moviepy.editor import (
    VideoFileClip, VideoClip, ImageClip, AudioFileClip, CompositeVideoClip,
    CompositeAudioClip, concatenate_videoclips, TextClip, ColorClip
)
from moviepy.audio.AudioClip import AudioArrayClip
import moviepy.video.fx.all as vfx


# ─────────────────────────────────────────────
# CONFIGURATION
# ─────────────────────────────────────────────

OUTPUT_FILE    = "output_final.mp4"
OUTPUT_RES     = (1080, 1920)          # 9:16 vertical (Reels / Shorts / TikTok)
FPS            = 24
FONT_SIZE      = 52
SUBTITLE_COLOR = "white"
SUBTITLE_FONT  = "Georgia-Bold"        # Change to a font you have installed
MUSIC_VOLUME   = 0.18                  # 0.0 – 1.0  (keep under voice)
VOICE_VOLUME   = 1.0

# ── IMAGE FILES (edit paths if needed) ──────
IMAGES = {
    1: "scene1.jpg",   # Royal chair, cigar, cinematic wide
    2: "scene2.jpg",   # Close-up at desk, intense gaze
    3: "scene3.jpg",   # Wide desk, leaning forward dominance
    4: "scene4.jpg",   # With cat, paintings behind
}

# ── OPTIONAL AUDIO FILES ────────────────────
VOICE_FILE = "voice.mp3"    # Set to None to skip
MUSIC_FILE = "music.mp3"    # Set to None to skip


# ─────────────────────────────────────────────
# SCENE DEFINITIONS
# Each scene = {
#   image_id    : which image to use
#   duration    : seconds this scene lasts
#   subtitle    : dialogue line shown
#   ken_burns   : (zoom_start, zoom_end, pan_x, pan_y)
#                  zoom > 1 = zoomed in.  pan in pixels.
#   brightness  : 0.0–2.0  (1.0 = original)
#   contrast    : 0.0–2.0
# }
# ─────────────────────────────────────────────

SCENES = [
    {
        "image_id"  : 1,
        "duration"  : 6.0,
        "subtitle"  : "It's not personal, Sonny.\nIt's strictly business.",
        "ken_burns" : {
            "zoom_start" : 1.10,
            "zoom_end"   : 1.25,
            "pan_x_start": -80,
            "pan_x_end"  : 0,
            "pan_y_start": 40,
            "pan_y_end"  : 0,
        },
        "brightness": 0.85,
        "contrast"  : 1.15,
    },
    {
        "image_id"  : 2,
        "duration"  : 5.5,
        "subtitle"  : "I'm with you now.\nDon't ask me about my business.",
        "ken_burns" : {
            "zoom_start" : 1.20,
            "zoom_end"   : 1.35,
            "pan_x_start": 0,
            "pan_x_end"  : 0,
            "pan_y_start": 0,
            "pan_y_end"  : -20,
        },
        "brightness": 0.80,
        "contrast"  : 1.20,
    },
    {
        "image_id"  : 3,
        "duration"  : 5.0,
        "subtitle"  : "I'll make him an offer\nhe can't refuse.",
        "ken_burns" : {
            "zoom_start" : 1.05,
            "zoom_end"   : 1.30,
            "pan_x_start": 0,
            "pan_x_end"  : 0,
            "pan_y_start": 60,
            "pan_y_end"  : 0,
        },
        "brightness": 0.75,
        "contrast"  : 1.25,
    },
    {
        "image_id"  : 4,
        "duration"  : 7.0,
        "subtitle"  : "You're my older brother, and I love you.\nNever hate your enemies—it affects your judgment.",
        "ken_burns" : {
            "zoom_start" : 1.15,
            "zoom_end"   : 1.05,
            "pan_x_start": 30,
            "pan_x_end"  : -30,
            "pan_y_start": -20,
            "pan_y_end"  : 20,
        },
        "brightness": 0.82,
        "contrast"  : 1.10,
    },
    {
        "image_id"  : 2,
        "duration"  : 6.0,
        "subtitle"  : "I'm not like my father…\nThat's my family, Kay. It's not me.",
        "ken_burns" : {
            "zoom_start" : 1.30,
            "zoom_end"   : 1.18,
            "pan_x_start": -40,
            "pan_x_end"  : 40,
            "pan_y_start": 0,
            "pan_y_end"  : 0,
        },
        "brightness": 0.70,
        "contrast"  : 1.30,
    },
    {
        "image_id"  : 3,
        "duration"  : 6.5,
        "subtitle"  : "I want to hear about your affairs.\nToday, I settle all family business.",
        "ken_burns" : {
            "zoom_start" : 1.08,
            "zoom_end"   : 1.22,
            "pan_x_start": 0,
            "pan_x_end"  : 0,
            "pan_y_start": -30,
            "pan_y_end"  : 30,
        },
        "brightness": 0.78,
        "contrast"  : 1.35,
    },
]

CROSSFADE_DURATION = 0.9   # seconds of crossfade between scenes


# ─────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────

def load_and_prep_image(path: str, target_w: int, target_h: int,
                         brightness: float, contrast: float) -> np.ndarray:
    """Load image, apply color grade, return numpy RGBA array."""
    img = Image.open(path).convert("RGB")

    # Scale to fill target size (cover mode — no black bars)
    img_ratio  = img.width / img.height
    tgt_ratio  = target_w / target_h
    if img_ratio > tgt_ratio:
        new_h = target_h
        new_w = int(new_h * img_ratio)
    else:
        new_w = target_w
        new_h = int(new_w / img_ratio)
    img = img.resize((new_w, new_h), Image.LANCZOS)

    # Slight cinematic grain
    img_array = np.array(img, dtype=np.float32)
    noise = np.random.normal(0, 3, img_array.shape).astype(np.float32)
    img_array = np.clip(img_array + noise, 0, 255).astype(np.uint8)
    img = Image.fromarray(img_array)

    # Color grade: brightness + contrast
    img = ImageEnhance.Brightness(img).enhance(brightness)
    img = ImageEnhance.Contrast(img).enhance(contrast)

    # Slight warm color shift (amber / sepia push)
    img_array = np.array(img, dtype=np.float32)
    img_array[:, :, 0] = np.clip(img_array[:, :, 0] * 1.06, 0, 255)  # R+
    img_array[:, :, 2] = np.clip(img_array[:, :, 2] * 0.88, 0, 255)  # B-
    img = Image.fromarray(img_array.astype(np.uint8))

    # Slight vignette
    img = apply_vignette(img)

    return np.array(img)


def apply_vignette(img: Image.Image) -> Image.Image:
    """Burn the edges dark — classic cinematic vignette."""
    w, h = img.size
    vignette = Image.new("L", (w, h), 0)
    draw = ImageDraw.Draw(vignette)

    # Radial gradient approximated with concentric ellipses
    steps = 80
    for i in range(steps, 0, -1):
        ratio  = i / steps
        margin_x = min(int(w * (1 - ratio) * 0.55), w // 2 - 1)
        margin_y = min(int(h * (1 - ratio) * 0.55), h // 2 - 1)
        brightness_val = int(255 * (ratio ** 1.6))
        draw.ellipse(
            [margin_x, margin_y, w - margin_x, h - margin_y],
            fill=brightness_val,
        )

    img_array = np.array(img, dtype=np.float32)
    vig_array = np.array(vignette, dtype=np.float32) / 255.0
    for c in range(3):
        img_array[:, :, c] = np.clip(img_array[:, :, c] * vig_array, 0, 255)
    return Image.fromarray(img_array.astype(np.uint8))


def make_smoke_layer(w: int, h: int, seed: int) -> np.ndarray:
    """Generate a soft drifting smoke/fog texture (single static field, animated via offset)."""
    rng = np.random.default_rng(seed)
    base = rng.normal(0, 1, (h // 4, w // 4))
    base_range = base.max() - base.min()
    smoke = Image.fromarray(((base - base.min()) / (base_range + 1e-6) * 255).astype(np.uint8))
    smoke = smoke.resize((w, h), Image.BICUBIC)
    smoke = smoke.filter(ImageFilter.GaussianBlur(radius=40))
    return np.array(smoke, dtype=np.float32)


def apply_smoke_drift(frame: np.ndarray, smoke_field: np.ndarray, t: float, intensity: float = 0.16) -> np.ndarray:
    """Overlay slowly drifting smoke onto a frame."""
    h, w = frame.shape[:2]
    shift = int((t * 18) % w)
    drifted = np.roll(smoke_field, shift, axis=1)
    drifted = (drifted / 255.0) * intensity
    out = frame.astype(np.float32)
    for c in range(3):
        out[:, :, c] = np.clip(out[:, :, c] + drifted * 90, 0, 255)
    return out.astype(np.uint8)


def apply_light_leak(frame: np.ndarray, t: float, w: int, h: int) -> np.ndarray:
    """Drifting warm amber light streak across one corner."""
    out = frame.astype(np.float32)
    cx = int(w * (0.15 + 0.15 * np.sin(t * 0.25)))
    cy = int(h * 0.1)
    yy, xx = np.mgrid[0:h, 0:w]
    dist = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
    radius = w * 0.55
    glow = np.clip(1.0 - dist / radius, 0, 1) ** 2 * 70
    out[:, :, 0] = np.clip(out[:, :, 0] + glow * 1.0, 0, 255)   # warm red
    out[:, :, 1] = np.clip(out[:, :, 1] + glow * 0.65, 0, 255)  # amber green
    out[:, :, 2] = np.clip(out[:, :, 2] + glow * 0.25, 0, 255)  # slight blue
    return out.astype(np.uint8)


def apply_film_grain(frame: np.ndarray, rng: np.random.Generator, strength: float = 9.0) -> np.ndarray:
    """Per-frame flickering grain — authentic analog film texture."""
    noise = rng.normal(0, strength, frame.shape[:2])
    out = frame.astype(np.float32)
    for c in range(3):
        out[:, :, c] = np.clip(out[:, :, c] + noise, 0, 255)
    return out.astype(np.uint8)


def apply_chromatic_aberration(frame: np.ndarray, shift: int = 3) -> np.ndarray:
    """Slight RGB channel split toward the edges — lens-glass cinematic look."""
    out = frame.copy()
    out[:, shift:, 0] = frame[:, :-shift, 0]     # red shifts right
    out[:, :-shift, 2] = frame[:, shift:, 2]     # blue shifts left
    return out


def make_ken_burns_clip(img_array: np.ndarray,
                         kb: dict,
                         duration: float,
                         output_w: int,
                         output_h: int,
                         fps: int) -> ImageClip:
    """
    Build a video clip from a still image with smooth Ken Burns motion.
    Renders each frame individually for best quality.
    """
    src_h, src_w = img_array.shape[:2]
    total_frames  = int(duration * fps)
    frames        = []

    smoke_field = make_smoke_layer(output_w, output_h, seed=hash(duration) % (2**32))
    grain_rng   = np.random.default_rng(hash((duration, kb["zoom_start"])) % (2**32))

    for i in range(total_frames):
        t = i / max(total_frames - 1, 1)   # 0.0 → 1.0
        t_seconds = i / fps

        # Ease-in-out cubic
        t_ease = t * t * (3 - 2 * t)

        zoom = kb["zoom_start"] + (kb["zoom_end"] - kb["zoom_start"]) * t_ease
        pan_x = int(kb["pan_x_start"] + (kb["pan_x_end"] - kb["pan_x_start"]) * t_ease)
        pan_y = int(kb["pan_y_start"] + (kb["pan_y_end"] - kb["pan_y_start"]) * t_ease)

        # Crop window size
        crop_w = int(output_w / zoom)
        crop_h = int(output_h / zoom)

        # Center crop with pan offset
        cx = src_w // 2 + pan_x
        cy = src_h // 2 + pan_y

        x1 = max(0, cx - crop_w // 2)
        y1 = max(0, cy - crop_h // 2)
        x2 = min(src_w, x1 + crop_w)
        y2 = min(src_h, y1 + crop_h)

        # Clamp to bounds
        if x2 - x1 < crop_w:
            x1 = max(0, x2 - crop_w)
        if y2 - y1 < crop_h:
            y1 = max(0, y2 - crop_h)

        crop = img_array[y1:y2, x1:x2]
        frame = np.array(Image.fromarray(crop).resize((output_w, output_h), Image.LANCZOS))

        # Cinematic post-processing stack
        frame = apply_chromatic_aberration(frame, shift=2)
        frame = apply_light_leak(frame, t_seconds, output_w, output_h)
        frame = apply_smoke_drift(frame, smoke_field, t_seconds)
        frame = apply_film_grain(frame, grain_rng, strength=7.0)

        frames.append(frame)

    # Combine frames into a clip
    def make_frame(t):
        idx = min(int(t * fps), len(frames) - 1)
        return frames[idx]

    return VideoClip(make_frame, duration=duration)


def _load_font(size: int) -> ImageFont.FreeTypeFont:
    """Try a few common system fonts, fall back to PIL default."""
    candidates = [
        "georgiab.ttf", "georgia.ttf",
        "arialbd.ttf", "arial.ttf",
        "C:/Windows/Fonts/georgiab.ttf",
        "C:/Windows/Fonts/arialbd.ttf",
    ]
    for name in candidates:
        try:
            return ImageFont.truetype(name, size)
        except Exception:
            continue
    return ImageFont.load_default()


def make_subtitle_clip(text: str, duration: float,
                        output_w: int, output_h: int):
    """Render a cinematic subtitle bar + text as a single static overlay (Pillow only, no ImageMagick)."""
    bar_h = 160
    overlay = Image.new("RGBA", (output_w, bar_h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    # Gradient dark bar behind text
    for row in range(bar_h):
        alpha = int(165 * (row / bar_h))
        draw.line([(0, row), (output_w, row)], fill=(0, 0, 0, alpha))

    font = _load_font(FONT_SIZE)

    # Word-wrap the text to fit width
    max_width = output_w - 160
    lines = []
    for raw_line in text.split("\n"):
        words = raw_line.split(" ")
        current = ""
        for word in words:
            trial = (current + " " + word).strip()
            bbox = draw.textbbox((0, 0), trial, font=font)
            if bbox[2] - bbox[0] <= max_width:
                current = trial
            else:
                if current:
                    lines.append(current)
                current = word
        if current:
            lines.append(current)

    # Draw each line centered, with a black stroke for legibility
    line_height = FONT_SIZE + 14
    total_h = line_height * len(lines)
    start_y = (bar_h - total_h) // 2 + 6

    for i, line in enumerate(lines):
        bbox = draw.textbbox((0, 0), line, font=font)
        text_w = bbox[2] - bbox[0]
        x = (output_w - text_w) // 2
        y = start_y + i * line_height
        draw.text((x, y), line, font=font, fill=(255, 255, 255, 255),
                  stroke_width=2, stroke_fill=(0, 0, 0, 255))

    overlay_array = np.array(overlay)

    sub_clip = (ImageClip(overlay_array)
                .set_duration(duration)
                .set_position(("center", output_h - bar_h)))

    return [sub_clip]


# ─────────────────────────────────────────────
# MAIN BUILD
# ─────────────────────────────────────────────

def build_video():
    W, H = OUTPUT_RES

    print("\n╔══════════════════════════════════════╗")
    print("║   CINEMATIC VIDEO BUILDER — START    ║")
    print("╚══════════════════════════════════════╝\n")

    # ── 1. Validate images ───────────────────
    for idx, path in IMAGES.items():
        if not os.path.exists(path):
            sys.exit(f"[ERROR] Image not found: {path}\n"
                     f"        Rename your files to match: {list(IMAGES.values())}")

    # ── 2. Pre-load & grade images ───────────
    print("[1/5] Loading and color-grading images...")
    prepped = {}
    for scene in SCENES:
        iid  = scene["image_id"]
        path = IMAGES[iid]
        key  = (iid, scene["brightness"], scene["contrast"])
        if key not in prepped:
            print(f"      → scene{iid}.jpg  (brightness={scene['brightness']}, contrast={scene['contrast']})")
            prepped[key] = load_and_prep_image(
                path, W * 2, H * 2,   # 2× oversample so Ken Burns never blurs
                scene["brightness"], scene["contrast"]
            )

    # ── 3. Build individual scene clips ──────
    print("\n[2/5] Rendering Ken Burns scenes...")
    scene_clips = []
    for i, scene in enumerate(SCENES):
        print(f"      Scene {i+1}/{len(SCENES)}: \"{scene['subtitle'][:40]}...\"")
        key       = (scene["image_id"], scene["brightness"], scene["contrast"])
        img_array = prepped[key]

        kb_clip   = make_ken_burns_clip(
            img_array, scene["ken_burns"],
            scene["duration"], W, H, FPS
        )

        sub_layers = make_subtitle_clip(scene["subtitle"], scene["duration"], W, H)

        layers = [kb_clip] + sub_layers
        composite = CompositeVideoClip(layers, size=(W, H)).set_duration(scene["duration"])
        scene_clips.append(composite)

    # ── 4. Concatenate with crossfades ────────
    print("\n[3/5] Joining scenes with crossfades...")
    final_clips = []
    for i, clip in enumerate(scene_clips):
        if i == 0:
            # Fade in from black
            clip = clip.fadein(1.2)
        if i == len(scene_clips) - 1:
            # Fade out to black
            clip = clip.fadeout(1.5)
        final_clips.append(clip)

    video = concatenate_videoclips(
        final_clips,
        method="compose",
        padding=-CROSSFADE_DURATION,
    )

    # ── 5. Audio ─────────────────────────────
    print("\n[4/5] Mixing audio...")
    audio_tracks = []

    if VOICE_FILE and os.path.exists(VOICE_FILE):
        print(f"      + Voice: {VOICE_FILE}")
        voice = AudioFileClip(VOICE_FILE).volumex(VOICE_VOLUME)
        audio_tracks.append(voice)
    else:
        print(f"      ⚠  No voice file found ({VOICE_FILE}). Skipping.")

    if MUSIC_FILE and os.path.exists(MUSIC_FILE):
        print(f"      + Music: {MUSIC_FILE}")
        music = (AudioFileClip(MUSIC_FILE)
                 .volumex(MUSIC_VOLUME)
                 .audio_loop(duration=video.duration))
        music = music.audio_fadein(2.0).audio_fadeout(3.0)
        audio_tracks.append(music)
    else:
        print(f"      ⚠  No music file found ({MUSIC_FILE}). Skipping.")

    if audio_tracks:
        mixed_audio = CompositeAudioClip(audio_tracks)
        video       = video.set_audio(mixed_audio)

    # ── 6. Export ─────────────────────────────
    print(f"\n[5/5] Exporting → {OUTPUT_FILE}")
    print(f"      Resolution : {W}×{H}")
    print(f"      FPS        : {FPS}")
    print(f"      Duration   : {video.duration:.1f}s")
    print("      Encoding   : H.264 / AAC  (this may take a few minutes...)\n")

    video.write_videofile(
        OUTPUT_FILE,
        fps=FPS,
        codec="libx264",
        audio_codec="aac",
        bitrate="8000k",
        audio_bitrate="320k",
        threads=4,
        preset="slow",          # better quality, slower encode
        ffmpeg_params=[
            "-crf", "16",       # 0=lossless, 23=default, 16=high quality
            "-pix_fmt", "yuv420p",
        ],
        logger="bar",
    )

    print(f"\n✅  Done!  Output saved to: {OUTPUT_FILE}")
    print("─" * 50)


# ─────────────────────────────────────────────
if __name__ == "__main__":
    build_video()

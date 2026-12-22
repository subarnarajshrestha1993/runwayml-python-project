"""Streamlit entry point. Local modes never use Runway."""
import os
from pathlib import Path
import streamlit as st
from dotenv import load_dotenv
from PIL import Image
from cineforge.video import FORMATS, render_video

load_dotenv(Path(__file__).resolve().parent / ".env")
st.set_page_config(page_title="CineForge AI", page_icon="🎬", layout="wide")


@st.cache_resource
def cpu_model():
    from cineforge.images import load_cpu_model
    return load_cpu_model()


st.title("CineForge AI")
st.caption("Create short films from scene images, locally generated artwork, or optional cloud video.")
with st.sidebar:
    st.header("Video settings")
    mode = st.radio("Generation mode", ["Upload images (local)",
                                        "AI images (local CPU)",
                                        "Runway (paid API)"])
    layout = st.selectbox("Format", list(FORMATS))
    duration = st.slider("Seconds per scene", 3, 15, 5,
                         disabled=mode == "Runway (paid API)")
    zoom = st.checkbox("Cinematic zoom", value=True,
                       disabled=mode == "Runway (paid API)")

if mode == "Runway (paid API)":
    st.info("Cloud-generated full-motion clips. Requires a Runway developer account and credits.")
    key = st.text_input("API key", type="password", value="")
    key = key or os.getenv("RUNWAYML_API_SECRET", "")
    prompt = st.text_area("Video prompt", height=140)
    model = st.text_input("Runway model ID", value="seedance2_5")
    confirm = st.checkbox("I understand this request may consume paid API credits.")
    if st.button("Generate cloud clip", type="primary", disabled=not confirm):
        st.session_state.pop("cloud_url", None)
        try:
            from cineforge.cloud import generate_clip
            with st.spinner("Waiting for Runway…"):
                st.session_state["cloud_url"] = generate_clip(
                    key, prompt, "1280:720" if layout.startswith("Landscape") else "720:1280",
                    model.strip())
        except ImportError:
            st.error("Install optional dependencies: python -m pip install -r requirements-runway.txt")
        except Exception as e:
            if "credit" in str(e).lower():
                st.error("Insufficient Runway credits. Use either local mode for no API charges.")
            else:
                st.error(f"Cloud generation failed ({type(e).__name__}). Verify key, account and model settings.")
    if st.session_state.get("cloud_url"):
        st.video(st.session_state["cloud_url"])
        st.link_button("Open generated clip", st.session_state["cloud_url"])
else:
    st.info("Local MP4 rendering: silent animated still images, not full-motion generative video.")
    if mode == "Upload images (local)":
        uploads = st.file_uploader("Add scene images in playback order",
                                   type=["png", "jpg", "jpeg", "webp"],
                                   accept_multiple_files=True)
        if uploads:
            st.caption(f"{len(uploads)} scenes • {len(uploads) * duration} seconds")
    else:
        st.warning("First use downloads several GB. CPU generation may take many minutes per scene. Start with one image.")
        prompts = st.text_area("One scene prompt per line", height=170,
                              placeholder="Cinematic sunrise over Kathmandu, soft morning mist")
        steps = st.slider("Image inference steps", 10, 30, 15)
        seed = st.number_input("Random seed", min_value=0, max_value=999999, value=42)
    if st.button("Render local video", type="primary"):
        st.session_state.pop("local_video", None)
        try:
            if mode == "Upload images (local)":
                if not uploads:
                    raise ValueError("Upload at least one image.")
                if len(uploads) > 30:
                    raise ValueError("Use at most 30 images.")
                images = []
                for upload in uploads:
                    with Image.open(upload) as img:
                        img.load()
                        images.append(img.copy())
            else:
                from cineforge.images import generate_image
                lines = [line.strip() for line in prompts.splitlines() if line.strip()]
                if not 1 <= len(lines) <= 10:
                    raise ValueError("Enter 1–10 scenes. Start with one.")
                with st.spinner("Loading local image model…"):
                    model_obj = cpu_model()
                images = []
                for i, line in enumerate(lines):
                    with st.spinner(f"Generating image {i+1}/{len(lines)}…"):
                        image = generate_image(model_obj, line, int(seed) + i, steps)
                    images.append(image)
                    st.image(image, caption=f"Scene {i+1}", width=320)
            bar = st.progress(0, text="Rendering scenes…")
            st.session_state["local_video"] = render_video(
                images, duration, FORMATS[layout], zoom, bar.progress)
            st.success("Video rendered.")
        except ImportError:
            st.error("Install CPU image dependencies: see README.md.")
        except Exception as exc:
            st.error(str(exc))
    if st.session_state.get("local_video"):
        st.video(st.session_state["local_video"])
        st.download_button("Download MP4", st.session_state["local_video"],
                           file_name="cineforge-video.mp4", mime="video/mp4")

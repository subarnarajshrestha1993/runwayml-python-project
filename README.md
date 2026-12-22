# CineForge AI

A Python/Streamlit video-generation project designed for a Windows laptop with Intel Iris Xe graphics, a Core i7-1260P and 16 GB RAM. Build scene-based MP4 videos with no per-request API charges, or optionally generate full-motion clips using Runway.

## Features

- Upload images and render multiple scenes with optional digital zoom.
- Generate 512×512 AI images locally using Stable Diffusion 1.5 on CPU.
- Export 720p landscape or portrait MP4, 24 FPS, variable scene length.
- Optional Runway text-to-video API with explicit paid-generation confirmation.
- Local FFmpeg processing; temporary image and clip files are cleaned up.
- No credentials required for local modes.

**Limitations:** local clips are silent animated still images, not full-motion diffusion videos. CPU image generation can be slow and use substantial memory. The first model download requires internet and several GB of disk space; close other memory-intensive applications. Try one scene first. Actual AI inference and Runway billing depend on your environment and account. No voiceover, music, subtitles, automatic script generation, or persistent projects yet.

## Quick start (Windows / PyCharm)

Python 3.11 is recommended. Open this folder in PyCharm and create a virtual environment, or run these commands in PowerShell from this folder:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

If you already have an activated virtual environment, use `python -m pip` and `python -m streamlit run app.py` instead.

Open http://localhost:8501. Select **Upload images (local)**, add images in playback order, pick layout and duration, click **Render local video** and download the MP4. This mode requires no AI model download or API key.

### Optional: local AI image generation

In the same virtual environment:
```powershell
python -m pip install torch --index-url https://download.pytorch.org/whl/cpu
python -m pip install -r requirements-ai.txt
python -m streamlit run app.py
```

Select **AI images (local CPU)**. Enter one prompt per line. Start with one scene and 15 inference steps. The model is downloaded and cached by Hugging Face. It can run offline after the files are available locally. Exported video is upscaled to 720p; original generated images are 512×512.

### Optional: Runway cloud generation (paid)

```powershell
python -m pip install -r requirements-runway.txt
Copy-Item .env.example .env
```

Get a key and credits at https://dev.runwayml.com/. Set RUNWAYML_API_SECRET in .env or enter the key in the app's masked input. Never commit .env. Select Runway mode, enter prompt and confirm credit usage. The default model ID is editable; check provider documentation for availability and supported settings. A 400 insufficient credits error is a billing issue, not a Python error. Local modes are unaffected.

## Example story: Safe Zone — Kathmandu

Enter one scene per line:
```
Cinematic Kathmandu skyline at sunset, post-apocalyptic atmosphere, orange mist
An armored rescue vehicle near a secluded fictional underground bunker, cinematic lighting
A group of survivors walking into a dim fictional concrete hallway, suspenseful atmosphere
A sealed steel door with red emergency lights, mysterious cinematic ending
```
With five seconds per scene, the output is 20 seconds.

## Architecture

```text
Streamlit UI
  ├── User-uploaded images ─┐
  ├── CPU diffusion images ─┴─ FFmpeg zoom + encode + concatenate → MP4
  └── Runway API (paid) ── cloud generation → hosted clip URL
```

## Project structure

- app.py — Streamlit user interface
- cineforge/video.py — FFmpeg video assembly
- cineforge/images.py — optional CPU image inference
- cineforge/cloud.py — optional Runway integration
- requirements*.txt — separate base, AI and cloud dependencies
- tests/test_video.py — renderer smoke tests and input validation
- .env.example — optional API configuration template
- .github/workflows/ci.yml — automated rendering tests (when at repository root)

Run tests with `python -m unittest discover -s tests -v`.

## Add to an existing GitHub repository safely

Extract the archive. Clone your repository if you do not already have it locally:

```powershell
git clone https://github.com/subarnarajshrestha1993/runwayml-python-project.git
cd runwayml-python-project
git switch -c cineforge-ai
```

Copy the extracted **cineforge-ai** folder into the repository (as a subfolder) to avoid overwriting any existing code. Then from the existing repository root:

```powershell
git add cineforge-ai
git status
git commit -m "Add CineForge AI local video generator"
git push -u origin cineforge-ai
```

Open a pull request into your default branch. If this project is installed as a subfolder, GitHub Actions does not auto-discover its nested workflow; move it to the repository-level .github/workflows and set its commands' working-directory to cineforge-ai if desired.

## References

- Stable Diffusion model: https://huggingface.co/stable-diffusion-v1-5/stable-diffusion-v1-5
- FFmpeg: https://ffmpeg.org/
- Runway SDK: https://docs.dev.runwayml.com/
- Streamlit: https://streamlit.io/

Model and service terms apply separately. Review them before public or commercial distribution.

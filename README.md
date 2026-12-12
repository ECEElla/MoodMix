# MoodMix

**An ambient-light-responsive music recommendation and playback system.**

MoodMix connects an ESP32-S3 camera to a Python application that interprets environmental lighting, analyzes audio features, ranks compatible tracks and controls a Sonos speaker. A Streamlit dashboard brings the camera, recommendations, playback controls and frequency spectrum together.

## Project demo

[**Watch the MoodMix demonstration video (Google Drive)**](https://drive.google.com/file/d/1heHTo_LJ7VOmnzprZePfS8YlgmmBTv1K/view?usp=drive_link)

The full demonstration is hosted on Google Drive; use the link above to watch it. The video is hosted externally rather than stored in this GitHub repository.

## System architecture

```mermaid
flowchart TD
    A[Ambient lighting] --> B[ESP32-S3 + OV5640 camera]
    B -->|HTTP JPEG capture| C[OpenCV HSV classification]
    D[Local MP3 library] --> E[Librosa audio analysis]
    E --> F[Feature catalog]
    C --> G[Mood-aware recommendation engine]
    F --> G
    G --> H[Streamlit dashboard]
    D --> I[Local HTTP server]
    H -->|Playback commands| J[Sonos speaker]
    I -->|Audio stream| J
    D --> K[STFT spectrum analysis]
    K --> H
```

## Technical features

- Embedded C firmware using ESP-IDF, Wi-Fi and an HTTP JPEG capture endpoint (`/capture`).
- HSV-based lighting classification with recent-frame voting to stabilize predictions.
- Audio analysis at 22.05 kHz: approximate BPM, RMS energy, spectral centroid and normalized STFT band power.
- Track compatibility combines tempo (45%), RMS energy (30%) and spectral similarity (25%). A configurable mood weight blends this score with the detected lighting category.
- Five-band, time-indexed spectrum visualization derived from the local audio file.
- Sonos playback over a local HTTP server, with dashboard playback and volume controls.

| Lighting | Music category |
| --- | --- |
| Blue | Chill |
| Green | Upbeat |
| Purple | Synthwave |
| Red | Motivational |

## Repository layout

| File | Purpose |
| --- | --- |
| `main/main.c` | ESP32-S3 camera and network firmware |
| `dashboard.py` | Streamlit interface and integration |
| `detect_color.py` | Standalone camera/color detection |
| `analyze_music.py` | Generate audio feature catalog |
| `recommend_songs.py` | Audio and mood compatibility scoring |
| `live_fft.py` | Cached time-indexed spectrum analysis |
| `serve_music.py` | Serve MP3 files without exposing firmware credentials |
| `moodmix.py` | Standalone lighting-driven playback |
| `test_mp3.py`, `test_sonos.py` | Manual hardware integration checks |
| `analyzed_songs.json` | Precomputed application feature catalog |
| `docs/` | Original library metadata and development notes |

## Getting started

### 1. Hardware and firmware

Use an ESP32-S3 camera board with PSRAM and an OV5640 camera matching the GPIO mapping in `main/main.c`, plus a Sonos speaker and a computer on the same trusted local network. The original dependency lock targets ESP-IDF 5.3.0.

From an ESP-IDF terminal in the repository root:

```powershell
Copy-Item main/wifi_config.example.h main/wifi_config.h
```

Edit the copied header with your own Wi-Fi credentials. It is ignored by Git. Confirm the camera pin mapping and PSRAM settings for your board before flashing.

```sh
idf.py set-target esp32s3
idf.py build
idf.py -p YOUR_SERIAL_PORT flash monitor
```

Record the camera IP printed by the firmware. The capture endpoint is unauthenticated; keep it on a trusted network and do not expose it to the internet.

### 2. Python environment

Python 3.11 is a reasonable starting point. In PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
$env:MOODMIX_CAMERA_URL = "http://YOUR_CAMERA_IP/capture"
$env:MOODMIX_LAPTOP_IP = "YOUR_COMPUTER_IP"
$env:MOODMIX_SONOS_IP = "YOUR_SONOS_IP"
```

The default addresses in the scripts are non-routable documentation placeholders. Replace them through the environment variables above. On macOS/Linux use `source .venv/bin/activate` and `export NAME=value` instead.

### 3. Music library

Audio files are intentionally not distributed. Add MP3s you have permission to use to the four category folders under `music/`, then regenerate the feature catalog:

```sh
python analyze_music.py
```

The included catalog illustrates the original analysis but requires matching audio files for playback. The older catalog and CSV in `docs/` use a different feature extraction method and are retained as reference only.

### 4. Start the system

In a separate terminal, from the repository root, start the local music-only HTTP server (use only on a trusted network):

```sh
python serve_music.py
```

In the configured Python terminal:

```sh
streamlit run dashboard.py
```

Allow local network access to port 8000 if needed. For component checks, run `python detect_color.py`, `python recommend_songs.py` or `python test_sonos.py`. The Sonos test changes playback and volume; run it only on your own speaker.

## Scope and limitations

This is a hardware/software prototype, not a production DJ mixer. Tempo estimates can be half- or double-time, RMS depends on mastering, and compatibility scores do not guarantee seamless transitions. The spectrum is computed from the audio file rather than a live microphone. Hardware operation depends on network reachability and the board pinout.

See [development notes](docs/development-notes.md) for project context. No music redistribution rights or open-source license are asserted by this repository.

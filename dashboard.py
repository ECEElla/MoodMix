import os
import time
from pathlib import Path
from collections import deque, Counter
from urllib.parse import quote

import cv2
import numpy as np
import requests
import soco
import streamlit as st
import pandas as pd
from recommend_songs import songs, recommend_with_mood
from live_fft import get_spectrum_at_time


# Dashboard Configuration
BASE_DIR = Path(__file__).resolve().parent

CAMERA_URL = os.getenv("MOODMIX_CAMERA_URL", "http://192.0.2.10/capture")
LAPTOP_IP = os.getenv("MOODMIX_LAPTOP_IP", "192.0.2.20")
SONOS_IP = os.getenv("MOODMIX_SONOS_IP", "192.0.2.30")

COLOR_FOLDERS = { "Blue": "blue_chill", "Green": "green_upbeat", "Purple": "purple_synthwave", "Red": "red_motivational" }

# Page setup
st.set_page_config(page_title="MoodMix", page_icon="🎵", layout="wide")


st.markdown("""

<style>

/* Main dashboard background */

.stApp {
    background:
        radial-gradient(
            ellipse at 15% 25%,
            rgba(122, 45, 225, 0.22),
            transparent 45%
        ),
        radial-gradient(
            ellipse at 85% 70%,
            rgba(0, 220, 255, 0.13),
            transparent 45%
        ),
        #090713;
    color: #F5F0FF;
}


/* Rotating DJ turntables */

.stApp::before,

.stApp::after {
    content: "";
    position: fixed;
    width: 380px;
    height: 380px;
    border-radius: 50%;
    pointer-events: none;
    z-index: 0;

    background:
        radial-gradient(circle,
            #C084FC 0%,
            #C084FC 3%,
            #20152F 4%,
            #20152F 14%,
            #0E0B17 15%,
            #171222 23%,
            #090713 24%,
            #171222 26%,
            #090713 28%,
            #171222 30%,
            #090713 33%,
            #171222 36%,
            #090713 40%,
            transparent 42%
        );

    border: 2px solid rgba(180, 100, 255, 0.16);
    box-shadow: 0 0 90px rgba(150, 70, 255, 0.13);
    opacity: 0.32;
    animation: spinVinyl 14s linear infinite;
}

.stApp::before {
    top: 16%;
    left: -160px;
}

.stApp::after {
    bottom: -160px;
    right: -140px;
    animation-direction: reverse;
}

@keyframes spinVinyl {
    from { transform: rotate(0deg); }
    to { transform: rotate(360deg); }
}

/* Keep dashboard content above background */

.stApp [data-testid="stMainBlockContainer"] {
    position: relative;
    z-index: 1;
}

/* Glass-style panels */

div[data-testid="stMetric"] {
    background: rgba(32, 23, 52, 0.75);
    border: 1px solid rgba(190, 130, 255, 0.22);
    border-radius: 16px;
    padding: 16px;
    box-shadow: 0 0 22px rgba(130, 70, 220, 0.08);
}

/* Purple buttons */

.stButton > button {
    background: linear-gradient(
        120deg, #6723A8, #A44BDE
    );
    color: white;
    border: 1px solid #B66CFF;
    border-radius: 12px;
    transition: all 0.2s ease;
}

.stButton > button:hover {
    color: white;
    border-color: #5DE7FF;
    box-shadow: 0 0 18px rgba(182, 108, 255, 0.5);
    transform: translateY(-2px);
}

/* Titles */

h1, h2, h3 {color: #F3E8FF !important;}

/* Smooth animated glow */

.stApp {
    background-size: 120% 120%;
    animation: ambientGlow 12s ease-in-out infinite alternate;
}

@keyframes ambientGlow {
    from { background-position: 0% 0%; }
    to { background-position: 100% 100%; }
}

/* Reduce the motion if requested */

@media (prefers-reduced-motion: reduce) {
    .stApp,
    .stApp::before,
    .stApp::after {
        animation: none !important;
    }
}
</style>

""", unsafe_allow_html=True)

st.title("🎵 MoodMix")
st.caption("Intelligent Lighting-Based DJ System")

st.markdown("""

<style>
.dj-equalizer {
    height: 42px;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 5px;
    margin: 12px 0 24px;
}

.dj-equalizer span {
    width: 6px;
    height: 12px;
    border-radius: 5px;
    background: linear-gradient(
        to top, #7C3AED, #22D3EE
    );

    box-shadow: 0 0 10px rgba(139, 92, 246, 0.4);
    animation: djBounce 0.8s ease-in-out infinite alternate;
}

.dj-equalizer span:nth-child(3n) {
    animation-duration: 0.45s;
}

.dj-equalizer span:nth-child(4n) {
    animation-duration: 1.1s;
}

.dj-equalizer span:nth-child(5n) {
    animation-delay: 0.3s;
}

@keyframes djBounce {
    from { height: 5px; }
    to { height: 38px; }
}
</style>

<div class="dj-equalizer">
    <span></span><span></span><span></span>
    <span></span><span></span><span></span>
    <span></span><span></span><span></span>
    <span></span><span></span><span></span>
    <span></span><span></span><span></span>
    <span></span><span></span><span></span>
</div>
""", unsafe_allow_html=True)


#Session state

if "history" not in st.session_state:
    st.session_state.history = deque(maxlen =8)

if "current_color" not in st.session_state:
    st.session_state.current_color = None

if "current_song" not in st.session_state:
    st.session_state.current_song = None

if "auto_mode" not in st.session_state:
    st.session_state.auto_mode = True

if "last_image" not in st.session_state:
    st.session_state.last_image = None

if "status_message" not in st.session_state:
    st.session_state.status_message = "Waiting for camera"


#Connecting to the hardware
@st.cache_resource

def get_speaker():
    return soco.SoCo(SONOS_IP)

def get_image():
    response = requests.get(CAMERA_URL, timeout=4)
    response.raise_for_status()

    data = np.frombuffer(response.content, np.uint8)
    image = cv2.imdecode(data, cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError("Invalid camera image")

    return image


#Color Detection

def detect_color(image):
    hsv = cv2.cvtColor( image, cv2.COLOR_BGR2HSV )
    height, width = hsv.shape[:2]

    region = hsv[height // 4:3 * height // 4, width // 4:3 * width // 4]
    valid = ((region[:, :, 1] > 45) &  (region[:, :, 2] > 40))

    if np.count_nonzero(valid) < 100:
        return "Unknown"

    pixels = region[valid]
    angles = (pixels[:, 0].astype(float)* np.pi / 90)

    hue = (np.arctan2(np.mean(np.sin(angles)), np.mean(np.cos(angles))) % (2 * np.pi)) * 90 / np.pi

    if hue < 10 or hue >= 170:
        return "Red"
    elif hue < 35:
        return "Unknown Color"
    elif hue < 85:
        return "Green"
    elif hue < 130:
        return "Blue"
    else:
        return "Purple"


# Sonos Playback Song

# Sends a song URL to Sonos and also updates dashboard state
def play_song(song):
    path = quote(song["relative_path"], safe="/")
    url = f"http://{LAPTOP_IP}:8000/music/{path}"
    
    speaker = get_speaker()
    speaker.play_uri(url)

    st.session_state.playback_started = time.monotonic()
    st.session_state.current_song = song
    st.session_state.status_message = (f"Playing {song['filename']}")

#Finds the first song in the folder of selected songs for the detected color
def choose_song(color):
    folder = COLOR_FOLDERS[color]
    matching = [song for song in songs if Path(song["relative_path"]).parent.name == folder]
    
    if not matching:
        return None
    
    # Choose the first analyzed song
    return matching[0]


#Moving FFT visualization
@st.fragment(run_every= "1s")

#Shows the saved song spectrum at the specific playback time
def moving_fft():
    current = st.session_state.current_song

    if current is None:
        st.info("Waiting for music playback...")
        return
    if "playback_started" not in st.session_state:
        st.info("Waiting for playback timing...")
        return
    
    elapsed = (time.monotonic() - st.session_state.playback_started)
    labels, values = get_spectrum_at_time(current["relative_path"], elapsed)
    
    fft_df = pd.DataFrame({ "Frequency Band": labels, "Relative Energy": values })
    
    st.bar_chart(fft_df.set_index("Frequency Band"))
    st.caption(f"Audio analysis at approximately " f"{elapsed:.1f} seconds.")


#Live camera and the automatic DJ

@st.fragment(run_every="1s")

#Updates  camera feed and switches songs after the stable color reading
def live_camera():
    try:

        image = get_image()
        detected = detect_color(image)
        
        st.session_state.last_image = image
        st.session_state.history.append(detected)
        
        history = st.session_state.history
        stable = Counter(history).most_common(1)[0][0]
        
        if (len(history) == history.maxlen and history.count(stable) >= 7 and stable in COLOR_FOLDERS and stable != st.session_state.current_color):
            st.session_state.current_color = stable
            if st.session_state.auto_mode:
                song = choose_song(stable)
                if song is not None:
                    play_song(song)
                    st.rerun(scope="app")
        
        col1, col2 = st.columns(2)
        
        with col1:
        
            st.subheader("📷 Live Camera")
            st.image(cv2.cvtColor(image, cv2.COLOR_BGR2RGB), width="stretch")
        with col2:
        
            st.subheader("💡 Lighting Detection")
            st.metric("Current detected color", detected)
            st.metric("Stable room color", st.session_state.current_color or "Waiting...")
            st.caption("Camera data received from " "ESP32-S3 over Wi-Fi")
    
    except Exception as error:
        st.warning(f"Camera connection issue: {error}")

#Establishing Dashboard Controls

st.session_state.auto_mode = st.toggle("Automatic lighting-based song selection", value=st.session_state.auto_mode)
live_camera()
st.divider()

# Now playing

st.subheader("🎧 Now Playing")
current = st.session_state.current_song

if current is None:
    st.info("Waiting for a detected lighting color " "to select the first song.")

else:

    st.markdown(f"### {current['filename']}")
    
    col1, col2, col3 = st.columns(3)
    col1.metric("BPM", f"{current['bpm']:.1f}")
    col2.metric("RMS Energy", f"{current['rms_energy']:.4f}")
    col3.metric("Spectral Centroid", f"{current['spectral_centroid']:.0f} Hz")
    
    st.subheader("📊 FFT Frequency Distribution")
    bands = current["frequency_bands"]
    spectrum_df = pd.DataFrame({ "Frequency Band": ["Bass", "Mids", "Treble"], "Relative Energy": [bands["bass"], bands["mids"], bands["treble"]] })
    
    st.bar_chart(spectrum_df.set_index("Frequency Band"))
    st.caption("Frequency distribution calculated " "from the audio file using FFT.")
    st.subheader("🎚️ Moving FFT Spectrum")
    
    moving_fft()
    
    st.divider()
    
    
    # Recommendations
    
    st.subheader("🎶 Recommended Next Songs")
    mood_weight = st.slider("Prioritize lighting mood", min_value=0, max_value=100, value=40, step=5) / 100
    
    recommendations = recommend_with_mood(current_song=current, color=st.session_state.current_color, mood_weight=mood_weight, top_n=3)
    for result in recommendations:
    
        song = result["song"]
        col1, col2, col3 = st.columns([4, 2, 1])
    
        with col1:
            st.write(f"**{song['filename']}**")
            st.caption(f"BPM: {song['bpm']:.1f} | " f"DJ match: {result['dj_score']:.1f}% | " f"Mood match: {result['mood_score']:.0f}%")
        with col2:
            st.metric("Combined Score", f"{result['score']:.1f}%")
        with col3:
            if st.button("Play", key=f"rec_{song['relative_path']}"):
                try:
    
                    play_song(song)
                    st.rerun()
                except Exception as error:
    
                    st.error(str(error))
    
    st.caption("Compatibility is an algorithmic " "similarity score, not a guaranteed " "DJ mixing success rate.")

st.divider()


#  Sonos Speaker Controls

st.subheader("🔊 Sonos Controls")

col1, col2, col3 = st.columns(3)

with col1:
    if st.button("▶ Play / Resume"):
        try:
            get_speaker().play()
        except Exception as error:
            st.error(str(error))

with col2:
    if st.button("⏸ Pause"):
        try:
            get_speaker().pause()
        except Exception as error:
            st.error(str(error))

with col3:
    if st.button("🔄 Refresh Dashboard"):
        st.rerun()

volume = st.slider("Speaker Volume", min_value=0, max_value=50, value=15)

if st.button("Set Volume"):
    try:
        get_speaker().volume = volume
        st.success("Volume updated")
    except Exception as error:
        st.error(str(error))

st.caption(st.session_state.status_message)

from pathlib import Path
import numpy as np
import librosa
import streamlit as st

BASE_DIR = Path(__file__).resolve().parent
MUSIC_DIR = BASE_DIR / "music"

# Loads and analyze the song once so the dashboard can reuse the data
@st.cache_data(show_spinner=False)

def load_spectrum(relative_path):
    path = MUSIC_DIR / relative_path
    y, sr = librosa.load(str(path), sr=22050, mono=True)

    hop_length = 512
    n_fft = 2048

    # Calculates frequency power for each short section of the song
    stft = librosa.stft(y, n_fft=n_fft, hop_length=hop_length)
    power = np.abs(stft) ** 2
    frequencies = librosa.fft_frequencies(sr=sr, n_fft=n_fft)

    bands = {
        "Bass": (20, 250),
        "Low mids": (250, 500),
        "Mids": (500, 2000),
        "High mids": (2000, 4000),
        "Treble": (4000, 10000)
    }

    spectrum = []

    #Adds up the power in each frequency band over time
    for low, high in bands.values():
        mask = (frequencies >= low) & (frequencies < high)
        band_power = np.sum(power[mask, :], axis=0)
        spectrum.append(band_power)

    spectrum = np.array(spectrum)

    # Convert each frame into relative frequency values
    totals = np.sum(spectrum, axis=0)
    totals = np.maximum(totals, 1e-10)
    spectrum = spectrum / totals

    #Matches the frequency data with timestamps
    times = librosa.frames_to_time(np.arange(spectrum.shape[1]), sr=sr, hop_length=hop_length)

    return times, spectrum, list(bands.keys())


def get_spectrum_at_time(relative_path, seconds):
    times, spectrum, labels = load_spectrum(relative_path)

    # Find the frame closest to the requested playback time
    index = np.searchsorted(times, seconds)
    index = max(0, min(index, len(times) - 1))

    values = spectrum[:, index]

    return labels, values

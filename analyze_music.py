# Takes MP3 songs, analyzes audio signals using fourier transform and frequency analysis, saves it to an output file
from pathlib import Path
import json

import librosa
import numpy as np

BASE_DIR = Path(__file__).resolve().parent
MUSIC_DIR = BASE_DIR / "music"
OUTPUT_FILE = BASE_DIR / "analyzed_songs.json"

def analyze_song(path):
    # Loads the audio at 22050 samples/second
    y, sr = librosa.load(str(path), sr =22050, mono=  True)

    if len(y) == 0:
        raise ValueError("Audio file is empty")

    #Estimates the song tempo using beat tracking imported from a library 
    tempo, _ = librosa.beat.beat_track(y=y, sr =sr)
    bpm = float(np.asarray(tempo).reshape(-1)[0])

    # Calculate the RMS energy
    rms = librosa.feature.rms(y=y)
    rms_mean = float(np.mean(rms))

    # Short-time Fourier transform (STFT)
    # This applies FFT to short sections of the audio
    stft = librosa.stft(y, n_fft = 2048, hop_length =512)
    power = np.abs(stft)** 2

    frequencies = librosa.fft_frequencies(sr= sr, n_fft = 2048 )

    # Calculate power in each frequency band
# Used differed frequencies so songs with different recording levels can be compared
    bands = {"bass": (20, 250), "mids": (250, 4000), "treble": (4000, 10000)}
    band_energy = {}

    for name, (low, high) in bands.items():
        mask = (frequencies >= low) & (frequencies <high)
        band_energy[name] = float(np.sum(power[mask]))

    # Normalize the total energy to relative energy fractions
    total_energy = sum(band_energy.values())

    if total_energy > 0:
        band_energy = { name: value/ total_energy for name, value in band_energy.items() }
    else:
        band_energy = {name: 0.0 for name in bands}

    #Calculates the spectral centroid (frequency brightness)
    centroid = librosa.feature.spectral_centroid(y=y, sr=sr)
    centroid_mean = float(np.mean(centroid))

    return {"filename": path.name,"relative_path": path.relative_to( MUSIC_DIR).as_posix(),"mood": path.parent.name,"bpm": round(bpm, 2),"rms_energy": round(rms_mean, 6), "spectral_centroid": round(centroid_mean, 2), "frequency_bands": {name: round(value, 5)for name, value in band_energy.items()}, "duration": round(len(y) / sr, 2)}


def main():
    results = []
    files = sorted(MUSIC_DIR.rglob("*.mp3"))

    print(f"Found {len(files)} MP3 files.\n")

    for index, path in enumerate(files, start=1):
        print(f"[{index}/{len(files)}] {path.name}")

        try:
            features = analyze_song(path)
            results.append(features)

            print(f"  BPM: {features['bpm']:.1f} | " f"RMS: {features['rms_energy']:.4f} | " f"Centroid: " f"{features['spectral_centroid']:.0f} Hz")

        except Exception as error:
            print("  ERROR:", error)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)

    print(f"\nSuccessfully analyzed {len(results)} songs.")
    print(f"Results saved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()

import json
import math
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

with open(BASE_DIR / "analyzed_songs.json", "r", encoding="utf-8") as f:
    songs = json.load(f)

#Accounts for songs with half-time or double-time beats
def bpm_similarity(a, b):
    differences = [abs(a - b), abs(a - 2*b), abs(2*a - b)]
    difference = min(differences)

    return math.exp(-difference / 20)

# Compare the RMS energy of two songs
def energy_similarity(a, b):
    if a <= 0 and b <= 0:
        return 1.0
    if a <= 0 or b <= 0:
        return 0.0

    return math.exp(-abs(math.log(a / b)))

#Compares the frequency distribution of two songs
def spectral_similarity(a, b):
    keys = ["bass", "mids", "treble"]

    vector_a = [a.get(key, 0) for key in keys]
    vector_b = [b.get(key, 0) for key in keys]

    dot = sum(x*y for x, y in zip(vector_a, vector_b))

    norm_a = math.sqrt(sum(x*x for x in vector_a))
    norm_b = math.sqrt(sum(x*x for x in vector_b))

    if norm_a == 0 or norm_b == 0:
        return 0.0

    return dot / (norm_a * norm_b)


def compatibility(current, candidate):
    bpm_score = bpm_similarity(current["bpm"], candidate["bpm"])
    energy_score = energy_similarity(current["rms_energy"], candidate["rms_energy"])
    spectrum_score = spectral_similarity(current["frequency_bands"], candidate["frequency_bands"])

    # calulated a weighted score based on tempo, energy, and frequency distribution
    total = 0.45 *bpm_score + 0.30* energy_score + 0.25*spectrum_score

    return round(total * 100, 1)


def recommend(current_song, top_n=3):
    candidates = []

    for song in songs:
        if song["relative_path"] == current_song["relative_path"]:
            continue
        score = compatibility(current_song, song)
        candidates.append((score, song))

    candidates.sort(key=lambda item: item[0], reverse=True)
    return candidates[:top_n]


def recommend_with_mood(current_song, color, mood_weight=0.4, top_n=3):
    color_folders = {"Blue": "blue_chill","Green": "green_upbeat", "Purple": "purple_synthwave", "Red": "red_motivational"}
    target_folder = color_folders.get(color)
    mood_weight = max(0.0, min(1.0, mood_weight))

    results = []

    for song in songs:
        if song["relative_path"] == current_song["relative_path"]:
            continue

        dj_score = compatibility(current_song, song)
        song_folder = Path(song["relative_path"]).parent.name

        # Compare the songs folder with the detected  color
        if target_folder is None:
            mood_score = 50.0
        elif song_folder == target_folder:
            mood_score = 100.0
        else:
            mood_score = 0.0

        # Combine the audio similarity with lighting mood
        final_score = (1 - mood_weight)*dj_score + mood_weight*mood_score

        results.append({"song": song, "score": round(final_score, 1),  "dj_score": round(dj_score, 1), "mood_score": mood_score})

    results.sort(key=lambda item: item["score"], reverse=True)
    return results[:top_n]


if __name__ == "__main__":
    
    if len(songs) < 2:
        print("Need at least two analyzed songs.")
    else:
        current = songs[0]

        print("Currently playing:", current["filename"])
        print("BPM:", current["bpm"])
        print("\nRecommended next songs:\n")

        for score, song in recommend(current):
            print(f"{song['filename']} | BPM: {song['bpm']} | Compatibility: {score}%")

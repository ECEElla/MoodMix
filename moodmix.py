import os
import time
from pathlib import Path
from collections import deque, Counter
from urllib.parse import quote

import cv2
import numpy as np
import requests
import soco

# Your working network addresses
CAMERA_URL = os.getenv("MOODMIX_CAMERA_URL", "http://192.0.2.10/capture")
LAPTOP_IP = os.getenv("MOODMIX_LAPTOP_IP", "192.0.2.20")
SONOS_IP = os.getenv("MOODMIX_SONOS_IP", "192.0.2.30")

MUSIC_DIR = Path(__file__).parent / "music"

COLOR_FOLDERS = {
    "Blue": "blue_chill",
    "Green": "green_upbeat",
    "Purple": "purple_synthwave",
    "Red": "red_motivational"
}

speaker = soco.SoCo(SONOS_IP)
history = deque(maxlen=8)

current_color = None


def get_image():
    response = requests.get(CAMERA_URL, timeout=5)
    response.raise_for_status()

    data = np.frombuffer(response.content, np.uint8)
    image = cv2.imdecode(data, cv2.IMREAD_COLOR)

    if image is None:
        raise ValueError("Invalid camera image")

    return image


def detect_color(image):
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)

    h, w = hsv.shape[:2]
    region = hsv[h//4:3*h//4, w//4:3*w//4]

    valid = (
        (region[:, :, 1] > 45) &
        (region[:, :, 2] > 40)
    )

    if np.count_nonzero(valid) < 100:
        return "Unknown"

    pixels = region[valid]

    angles = pixels[:, 0].astype(float) * np.pi / 90

    hue = (
        np.arctan2(
            np.mean(np.sin(angles)),
            np.mean(np.cos(angles))
        ) % (2 * np.pi)
    ) * 90 / np.pi

    if hue < 10 or hue >= 170:
        return "Red"
    elif hue < 35:
        return "Unknown"
    elif hue < 85:
        return "Green"
    elif hue < 130:
        return "Blue"
    else:
        return "Purple"


def select_song(color):
    folder = MUSIC_DIR / COLOR_FOLDERS[color]

    songs = sorted(folder.glob("*.mp3"))

    if not songs:
        raise FileNotFoundError(
            f"No MP3 files in {folder}"
        )

    return songs[0]


def play_song(song):
    relative_path = song.relative_to(Path(__file__).parent)
    path = quote(relative_path.as_posix(), safe="/")

    url = f"http://{LAPTOP_IP}:8000/{path}"

    speaker.volume = 15
    speaker.play_uri(url)

    print("Now playing:", song.name)


print("MoodMix started!")
print("Press Ctrl+C to stop.")

try:
    while True:
        image = get_image()
        detected = detect_color(image)

        history.append(detected)

        stable = Counter(history).most_common(1)[0][0]

        if (
            len(history) == history.maxlen
            and stable in COLOR_FOLDERS
            and history.count(stable) >= 7
            and stable != current_color
        ):
            print("New lighting mood:", stable)

            song = select_song(stable)
            play_song(song)

            current_color = stable

        print("Detected:", detected, "| Stable:", stable)

        time.sleep(0.5)

except KeyboardInterrupt:
    print("\nMoodMix stopped.")

import os
import soco
from urllib.parse import quote

# Replace this with your laptop's IPv4 address
LAPTOP_IP = os.getenv("MOODMIX_LAPTOP_IP", "192.0.2.20")

# Replace with the actual MP3 filename
SONG_FILE = "music/test_song.mp3"

speaker = soco.SoCo(os.getenv("MOODMIX_SONOS_IP", "192.0.2.30"))

song_url = (
    f"http://{LAPTOP_IP}:8000/"
    f"{quote(SONG_FILE, safe='/')}"
)

print("Playing:", song_url)

speaker.volume = 15
speaker.play_uri(song_url)

print("Playback command sent!")

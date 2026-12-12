import soco

print("Searching for Sonos speakers...")

speaker = soco.discovery.any_soco(timeout=10)

if speaker is None:
    print("ERROR: No Sonos speaker found.")
else:
    print("SUCCESS! Connected to Sonos.")
    print("Speaker name:", speaker.player_name)
    print("IP address:", speaker.ip_address)
    print("Current volume:", speaker.volume)

    # Save original volume
    original_volume = speaker.volume

    # Test changing volume
    speaker.volume = 20
    print("Volume changed to:", speaker.volume)

    input("Check your Sonos app. Press Enter to restore volume...")

    # Restore original volume
    speaker.volume = original_volume
    print("Volume restored!")

    # Test pause and resume
    speaker.pause()
    print("Music paused!")

    input("Press Enter to resume music...")

    speaker.play()
    print("Music resumed!")

import os
import cv2
import numpy as np
import requests
import time
from collections import deque, Counter

# Your ESP32-S3-CAM IP address
CAMERA_URL = os.getenv("MOODMIX_CAMERA_URL", "http://192.0.2.10/capture")

# Store recent color predictions
color_history = deque(maxlen=5)

def classify_color(h, s, v):
    """
    Classify lighting color using HSV values.
    OpenCV hue ranges from 0 to 179.
    """

    if s < 45 or v < 40:
        return "Unknown"

    if h < 10 or h >= 170:
        return "Red"
    elif h < 35:
        return "Yellow"
    elif h < 85:
        return "Green"
    elif h < 130:
        return "Blue"
    elif h < 170:
        return "Purple"

    return "Unknown"


def get_camera_image():
    response = requests.get(CAMERA_URL, timeout=5)
    response.raise_for_status()

    image_array = np.frombuffer(response.content, np.uint8)
    image = cv2.imdecode(image_array, cv2.IMREAD_COLOR)

    if image is None:
        raise RuntimeError("Could not decode camera image")

    return image


def detect_color(image):
    # Convert image from BGR to HSV
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)

    height, width = hsv.shape[:2]

    # Analyze only the center of the image
    region = hsv[
        height // 4: 3 * height // 4,
        width // 4: 3 * width // 4
    ]

    # Exclude dark and nearly gray pixels
    valid = (
        (region[:, :, 1] > 45) &
        (region[:, :, 2] > 40)
    )

    if np.count_nonzero(valid) < 100:
        return "Unknown", (0, 0, 0)

    pixels = region[valid]

    # Use median saturation and brightness
    s = float(np.median(pixels[:, 1]))
    v = float(np.median(pixels[:, 2]))

    # Circular mean handles red hue wraparound
    angles = pixels[:, 0].astype(float) * 2 * np.pi / 180

    mean_sin = np.mean(np.sin(angles))
    mean_cos = np.mean(np.cos(angles))

    h = (
        np.arctan2(mean_sin, mean_cos)
        % (2 * np.pi)
    ) * 180 / (2 * np.pi)

    return classify_color(h, s, v), (h, s, v)


print("MoodMix color detection started!")
print("Press Q in the camera window to quit.")

while True:
    try:
        image = get_camera_image()

        color, hsv_values = detect_color(image)

        color_history.append(color)

        # Smooth predictions using majority voting
        stable_color = Counter(color_history).most_common(1)[0][0]

        # Display detection on camera image
        cv2.putText(
            image,
            f"Detected: {stable_color}",
            (10, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 255, 255),
            2
        )

        cv2.imshow("MoodMix Camera", image)

        print(
            f"Color: {stable_color} | "
            f"HSV: {tuple(round(x, 1) for x in hsv_values)}"
        )

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

        time.sleep(0.3)

    except requests.RequestException as error:
        print("Camera connection error:", error)
        time.sleep(2)

    except Exception as error:
        print("Error:", error)
        break

cv2.destroyAllWindows()

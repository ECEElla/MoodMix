# MoodMix | Intelligent Lighting-Based Music Recommendation System

`Embedded Systems` `IoT` `Computer Vision` `Digital Signal Processing`

MoodMix is an embedded IoT system that dynamically responds to ambient lighting through computer vision, digital signal processing, and automated music playback.

An ESP32-S3 microcontroller equipped with an OV5640 camera captures environmental images and transmits them over Wi-Fi to a Python-based processing system. Using HSV color-space analysis and temporal filtering, the system identifies dominant lighting colors and automatically selects compatible music.

A weighted recommendation algorithm evaluates tempo, energy, and spectral characteristics to identify compatible tracks, while an interactive Streamlit dashboard provides camera visualization, audio analysis, playback controls, and song recommendations through a Sonos One speaker.

**Developers:** Ella Gedeon and Jaidee Schirmer  
**University:** University of Southern California  
**Course:** EE 250 — Final Project

## Project Demonstration

[Watch the Full MoodMix Demonstration](https://drive.google.com/file/d/1heHTo_LJ7VOmnzprZePfS8YlgmmBTv1K/view?usp=drive_link)

The demonstration showcases the integration of embedded hardware, environmental color detection, music recommendations, wireless communication, and automated speaker playback.

## Key Features

- ESP32-S3 and OV5640 camera hardware integration
- Wireless image acquisition over Wi-Fi and HTTP
- Real-time ambient lighting color detection
- HSV color-space analysis and temporal filtering
- Automated lighting-based music selection
- Digital audio feature extraction using STFT
- Weighted song similarity and recommendation algorithm
- Interactive Streamlit dashboard
- Wireless Sonos One playback and volume control
- Local HTTP server for audio distribution

## System Architecture

MoodMix operates through three interconnected hardware nodes.

### Node 1 — Embedded Sensor System

**ESP32-S3 + OV5640 Camera**

- Captures images of the surrounding lighting environment.
- Uses embedded C firmware developed with ESP-IDF 5.3.
- Hosts an HTTP endpoint for wireless image retrieval.
- Communicates with the processing system over Wi-Fi.

### Node 2 — Processing and Control System

**Laptop + Python**

- Retrieves images from the ESP32-S3.
- Processes camera images using OpenCV.
- Determines dominant lighting colors.
- Extracts and evaluates audio characteristics.
- Generates compatible song recommendations.
- Hosts the Streamlit dashboard and local music server.
- Sends playback commands to the Sonos speaker.

### Node 3 — Network Audio Output

**Sonos One**

- Receives playback commands through the SoCo Python library.
- Retrieves MP3 files through the laptop's HTTP server.
- Provides automated wireless audio playback.

## Computer Vision and Color Detection

Camera images are converted from RGB/BGR representations into the HSV (Hue, Saturation, Value) color space for dominant lighting color classification.

To improve detection reliability, the system:

- Filters dark and low-saturation pixels.
- Evaluates dominant hue values.
- Compares consecutive color readings.
- Confirms lighting changes before triggering music transitions.

Temporal filtering reduces unintended song changes caused by inconsistent camera readings or temporary lighting fluctuations.

## Digital Signal Processing

Audio characteristics are extracted from MP3 files using Librosa and NumPy.

The extracted features include:

| Feature | Purpose |
|---|---|
| BPM | Measures musical tempo |
| RMS Energy | Represents signal energy |
| Spectral Centroid | Characterizes spectral brightness |
| Frequency Distribution | Describes frequency-domain content |
| STFT | Evaluates time-varying frequency characteristics |

Extracted audio features are stored for use during music playback and recommendation generation.

## Music Recommendation Algorithm

The recommendation system combines lighting-based music categorization with weighted audio similarity scoring.

| Similarity Metric | Weight |
|---|---:|
| BPM Similarity | 45% |
| Energy Similarity | 30% |
| Spectral Similarity | 25% |

The detected lighting color determines the initial music category. Available tracks are subsequently ranked according to their audio characteristics, and the three highest-ranked recommendations are displayed on the dashboard.

## Interactive Dashboard

The Streamlit dashboard provides a centralized interface for monitoring and controlling the system.

Dashboard functionality includes:

- Camera feed visualization
- Current lighting color detection
- Current song information
- Audio feature visualization
- Recommended tracks
- Playback controls
- Volume adjustment
- Manual song selection

## Technologies

### Hardware

- ESP32-S3 microcontroller
- OV5640 camera module
- Sonos One wireless speaker
- RGB lighting source
- Host computer

### Software and Frameworks

| Technology | Application |
|---|---|
| C | Embedded firmware |
| Python | Processing and system integration |
| ESP-IDF 5.3 | Embedded development |
| OpenCV | Computer vision |
| NumPy | Numerical and signal processing |
| Librosa | Audio feature extraction |
| Pandas | Audio feature data management |
| Streamlit | Interactive dashboard |
| SoCo | Sonos communication |
| Requests | HTTP communication |
| SoundFile | Audio processing |

### Communication Protocols

- Wi-Fi
- HTTP
- Network-based Sonos playback control

## Installation and Setup

### 1. Prerequisites

- Python 3
- ESP-IDF 5.3
- Visual Studio Code
- ESP32-S3 with OV5640 camera
- Sonos One speaker
- Shared local Wi-Fi network

### 2. Install Python Dependencies

Run the following command from the project directory:

`python -m pip install -r requirements.txt`

### 3. Configure and Flash the ESP32-S3

Configure the Wi-Fi credentials and camera GPIO assignments for your hardware.

From an ESP-IDF terminal, run:

- `idf.py set-target esp32s3`
- `idf.py menuconfig`
- `idf.py build`
- `idf.py -p COMX flash monitor`

Replace `COMX` with the appropriate serial port.

### 4. Configure Network Connections

Connect the ESP32-S3, host computer, and Sonos One to the same local network.

Configure the following network parameters according to the repository's configuration files:

- `CAMERA_URL` — ESP32 camera HTTP endpoint
- `LAPTOP_IP` — Host computer IP address
- `SONOS_IP` — Sonos One IP address

### 5. Configure the Music Library

Add locally available MP3 files to the music directory and configure the associated audio feature catalog.

Music files are excluded from the public repository to avoid unauthorized redistribution.

### 6. Launch the System

Start the local music HTTP server using the server implementation included in the repository.

In a separate terminal, launch the dashboard:

`python -m streamlit run dashboard.py`

## Engineering Challenges and Solutions

| Challenge | Solution |
|---|---|
| Inconsistent network connectivity | Verified local network configuration and device IP addresses |
| Sonos unable to retrieve local audio files | Implemented HTTP-based music hosting |
| Unstable lighting classification | Applied HSV filtering and consecutive-reading validation |
| Unintended music transitions | Implemented temporal filtering |
| Selecting compatible tracks | Developed weighted audio similarity scoring |

## Current Limitations

- Audio features are preprocessed from MP3 files rather than measured from live speaker output.
- Lighting-to-music associations are predefined rather than personalized.
- Color detection performance depends on environmental lighting and camera positioning.
- All hardware nodes require compatible local network connectivity.

## Future Improvements

- Adaptive and personalized music recommendations
- Live audio signal acquisition and analysis
- Improved environmental color calibration
- Automatic network device discovery
- Expanded music library support
- Improved embedded processing capabilities

## Development and Acknowledgments

Developed collaboratively by Ella Gedeon and Jaidee Schirmer at the University of Southern California as an EE 250 final project.

AI-assisted development tools were used to support technical research, implementation, and debugging.

## Project Purpose

MoodMix demonstrates the integration of embedded hardware, wireless communication, computer vision, digital signal processing, and application development into a functional, interconnected IoT system.

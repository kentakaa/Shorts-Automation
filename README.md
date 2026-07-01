# AutoShorts Pipeline: The Zero-Touch Video Automation Engine

A robust, distributed backend architecture designed to completely automate the lifecycle of short-form content. This pipeline scrapes text, generates AI audio, renders video using cloud GPUs, and automatically publishes the final output to Instagram Reels and YouTube Shorts without any manual intervention.

## System Architecture

This project is built on a decoupled, producer-consumer architecture to optimize resource usage:

1. **The Producer (Local Node):** * Scrapes stories from Reddit using session authentication and advanced regex-based filtering.
   * Generates custom scripts and AI voiceovers.
   * Pushes the raw assets and state metadata (JSON) to Google Drive via API.
2. **The Worker (Cloud Node - Google Colab T4 GPU):** * Fetches pending jobs from Drive.
   * Uses OpenAI's `Whisper` for frame-accurate word timestamps.
   * Renders the final vertical video using `MoviePy` and pushes it back to the cloud.
3. **The Publisher (API Engine):** * Downloads the completed `.mp4` and `.json` metadata via Google Drive API.
   * Dynamically opens a `pyngrok` tunnel to serve the video locally.
   * Pushes the video to **Meta Graph API (Instagram)** and **YouTube Data API v3**.
   * Handles JSON-based state management to avoid race conditions and ensure safe file cleanup.

## Key Features

* **Advanced Batch Processing:** Processes stories in batches to respect API rate limits and hardware constraints.
* **Smart Filtering:** Uses custom Regex logic to filter specific POVs and high-quality stories.
* **Distributed Rendering:** Offloads heavy video rendering to Colab GPUs, keeping the local machine free.
* **State Management:** Uses dynamic JSON files to track upload status across multiple platforms (IG/YT) before triggering cleanup protocols.
* **API-to-API Communication:** Zero reliance on local file system constraints; fully cloud-synced using Google Drive API.

## Tech Stack

* **Core:** Python 3.x
* **Video/Audio Processing:** MoviePy, OpenAI Whisper
* **Cloud Storage:** Google Drive API v3
* **Publishing APIs:** Meta Graph API (Instagram Reels), YouTube Data API v3 (OAuth 2.0)
* **Networking:** Pyngrok, curl_cffi, Requests

## How It Works (The Flow)

1. `scraper.py` finds the perfect story.
2. `ai_brain.py` & `voice_engine.py` create the script and audio.
3. `drive_engine.py` securely uploads these raw files to the `Pending_Jobs` cloud queue.
4. The **Colab Worker** renders the video and moves it to `Completed_Jobs`.
5. `youtube_engine.py` & `instagram_engine.py` fetch the final video, publish it, update the state, and nuke the files permanently. 

## Under development


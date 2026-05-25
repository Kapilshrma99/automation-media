"""
Luma Dream Machine video generation service.
"""
import logging
import os
import time
from typing import Any

import requests

from app.config import (
    LUMA_API_KEY,
    LUMA_ASPECT_RATIO,
    LUMA_GENERATION_DURATION,
    LUMA_MODEL,
    LUMA_POLL_INTERVAL_SECONDS,
    LUMA_RESOLUTION,
    LUMA_TIMEOUT_SECONDS,
)

logger = logging.getLogger(__name__)


class LumaVideoService:
    BASE_URL = "https://api.lumalabs.ai/dream-machine/v1/generations"

    def __init__(self):
        self.api_key = LUMA_API_KEY
        self.model = LUMA_MODEL
        self.resolution = LUMA_RESOLUTION
        self.aspect_ratio = LUMA_ASPECT_RATIO
        self.generation_duration = LUMA_GENERATION_DURATION
        self.poll_interval_seconds = LUMA_POLL_INTERVAL_SECONDS
        self.timeout_seconds = LUMA_TIMEOUT_SECONDS

    @property
    def enabled(self) -> bool:
        return bool(self.api_key)

    def generate_video(self, prompt: str, output_path: str) -> str:
        if not self.enabled:
            raise RuntimeError("Luma video generation is not configured")

        generation = self._create_generation(prompt)
        generation_id = generation["id"]
        logger.info("Started Luma generation: %s", generation_id)

        completed = self._poll_generation(generation_id)
        video_url = completed.get("assets", {}).get("video")
        if not video_url:
            raise RuntimeError(f"Luma generation completed without a video asset: {generation_id}")

        self._download_video(video_url, output_path)
        logger.info("Downloaded Luma video asset: %s", output_path)
        return output_path

    def _headers(self) -> dict[str, str]:
        return {
            "accept": "application/json",
            "authorization": f"Bearer {self.api_key}",
            "content-type": "application/json",
        }

    def _create_generation(self, prompt: str) -> dict[str, Any]:
        payload = {
            "prompt": prompt,
            "model": self.model,
            "aspect_ratio": self.aspect_ratio,
            "resolution": self.resolution,
            "duration": self.generation_duration,
        }

        response = requests.post(
            self.BASE_URL,
            headers=self._headers(),
            json=payload,
            timeout=60,
        )
        response.raise_for_status()
        return response.json()

    def _poll_generation(self, generation_id: str) -> dict[str, Any]:
        started_at = time.time()
        status_url = f"{self.BASE_URL}/{generation_id}"

        while True:
            response = requests.get(
                status_url,
                headers={
                    "accept": "application/json",
                    "authorization": f"Bearer {self.api_key}",
                },
                timeout=30,
            )
            response.raise_for_status()
            payload = response.json()
            state = payload.get("state")

            if state == "completed":
                return payload

            if state == "failed":
                raise RuntimeError(payload.get("failure_reason") or "Luma generation failed")

            if time.time() - started_at > self.timeout_seconds:
                raise TimeoutError(f"Luma generation timed out after {self.timeout_seconds} seconds")

            logger.info("Waiting for Luma generation %s, current state: %s", generation_id, state)
            time.sleep(self.poll_interval_seconds)

    def _download_video(self, video_url: str, output_path: str) -> None:
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with requests.get(video_url, stream=True, timeout=120) as response:
            response.raise_for_status()
            with open(output_path, "wb") as output_file:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        output_file.write(chunk)

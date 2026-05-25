"""
Text-to-Speech Service
Supports both real API (Google Cloud TTS, ElevenLabs) and dummy fallback
"""
import os
import logging
from pathlib import Path
from typing import Optional
import wave
import struct

logger = logging.getLogger(__name__)


class TTSService:
    def __init__(self, api_key: Optional[str] = None, service: str = "google"):
        self.api_key = api_key
        self.service = service
        self.use_dummy = not api_key or api_key == ""

    def generate_voiceover(self, script: str, output_path: str) -> str:
        """
        Generate voiceover from script
        
        Args:
            script: The script text to convert to speech
            output_path: Path where the audio file will be saved
        
        Returns:
            Path to the generated audio file
        """
        if self.use_dummy:
            return self._generate_dummy_audio(script, output_path)
        
        try:
            if self.service == "google":
                return self._generate_with_google(script, output_path)
            elif self.service == "elevenlabs":
                return self._generate_with_elevenlabs(script, output_path)
            else:
                return self._generate_dummy_audio(script, output_path)
        except Exception as e:
            logger.error(f"Error generating voiceover: {e}")
            logger.info("Falling back to dummy audio")
            return self._generate_dummy_audio(script, output_path)

    def _generate_with_google(self, script: str, output_path: str) -> str:
        """Generate audio using Google Cloud TTS"""
        try:
            from google.cloud import texttospeech
            
            client = texttospeech.TextToSpeechClient()
            
            input_text = texttospeech.SynthesisInput(text=script)
            
            voice = texttospeech.VoiceSelectionParams(
                language_code="en-US",
                ssml_gender=texttospeech.SsmlVoiceGender.NEUTRAL,
            )
            
            audio_config = texttospeech.AudioConfig(
                audio_encoding=texttospeech.AudioEncoding.MP3,
                speaking_rate=1.0,
                pitch=0.0,
            )
            
            response = client.synthesize_speech(
                input=input_text, voice=voice, audio_config=audio_config
            )
            
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            with open(output_path, "wb") as out:
                out.write(response.audio_content)
            
            logger.info(f"Generated voiceover: {output_path}")
            return output_path
        except ImportError:
            logger.warning("Google Cloud TTS library not installed")
            return self._generate_dummy_audio(script, output_path)

    def _generate_with_elevenlabs(self, script: str, output_path: str) -> str:
        """Generate audio using ElevenLabs API"""
        try:
            import requests
            
            url = "https://api.elevenlabs.io/v1/text-to-speech/21m00Tcm4TlvDq8ikWAM"
            headers = {
                "xi-api-key": self.api_key,
                "Content-Type": "application/json"
            }
            data = {
                "text": script,
                "model_id": "eleven_monolingual_v1",
                "voice_settings": {
                    "stability": 0.5,
                    "similarity_boost": 0.75
                }
            }
            
            response = requests.post(url, json=data, headers=headers)
            response.raise_for_status()
            
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            with open(output_path, "wb") as f:
                f.write(response.content)
            
            logger.info(f"Generated voiceover: {output_path}")
            return output_path
        except ImportError:
            logger.warning("Requests library not installed")
            return self._generate_dummy_audio(script, output_path)

    def _generate_dummy_audio(self, script: str, output_path: str) -> str:
        """Generate a dummy audio file (silent WAV)"""
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        # Create a simple WAV file with silence
        # Estimate duration based on speech rate (150 wpm = 2.5 words/sec)
        word_count = len(script.split())
        duration_seconds = max(15, word_count / 2.5)  # At least 15 seconds
        
        sample_rate = 44100
        num_samples = int(sample_rate * duration_seconds)
        
        # Convert output path to .wav if it's .mp3
        wav_path = output_path.replace(".mp3", ".wav")
        
        with wave.open(wav_path, "w") as wav_file:
            wav_file.setnchannels(1)  # Mono
            wav_file.setsampwidth(2)  # 16-bit
            wav_file.setframerate(sample_rate)
            
            # Write silence
            silence = b"\x00\x00" * num_samples
            wav_file.writeframes(silence)
        
        logger.info(f"Generated dummy audio (silent): {wav_path}")
        return wav_path

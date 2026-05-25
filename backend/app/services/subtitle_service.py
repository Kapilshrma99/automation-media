"""
Subtitle Service - Generates SRT format subtitles
"""
import logging
from pathlib import Path
from typing import List, Tuple
import re

logger = logging.getLogger(__name__)


class SubtitleService:
    @staticmethod
    def generate_subtitles(script: str, duration: int, output_path: str) -> str:
        """
        Generate SRT format subtitles from script
        
        Args:
            script: The script text
            duration: Total video duration in seconds
            output_path: Path to save SRT file
        
        Returns:
            Path to the generated subtitle file
        """
        # Remove pause markers and clean up script
        cleaned_script = script.replace("[PAUSE]", "")
        
        # Split script into sentences
        sentences = SubtitleService._split_sentences(cleaned_script)
        
        if not sentences:
            sentences = [cleaned_script]
        
        # Calculate subtitle timing
        subtitles = SubtitleService._calculate_timing(sentences, duration)
        
        # Write to SRT file
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, "w", encoding="utf-8") as f:
            for idx, (start, end, text) in enumerate(subtitles, 1):
                f.write(f"{idx}\n")
                f.write(f"{SubtitleService._format_time(start)} --> {SubtitleService._format_time(end)}\n")
                f.write(f"{text}\n\n")
        
        logger.info(f"Generated subtitles: {output_path}")
        return output_path

    @staticmethod
    def _split_sentences(text: str) -> List[str]:
        """Split text into sentences"""
        # Replace common abbreviations to avoid false splits
        text = re.sub(r'Mr\.', 'Mr', text)
        text = re.sub(r'Dr\.', 'Dr', text)
        text = re.sub(r'Mrs\.', 'Mrs', text)
        
        # Split by sentence endings
        sentences = re.split(r'[.!?]+', text)
        sentences = [s.strip() for s in sentences if s.strip()]
        
        return sentences

    @staticmethod
    def _calculate_timing(sentences: List[str], total_duration: int) -> List[Tuple[float, float, str]]:
        """
        Calculate timing for each subtitle
        Distribute evenly across the video duration
        """
        if not sentences:
            return []
        
        subtitles = []
        time_per_subtitle = total_duration / len(sentences)
        
        for idx, sentence in enumerate(sentences):
            start_time = idx * time_per_subtitle
            end_time = (idx + 1) * time_per_subtitle
            
            # Add 0.5 second padding to prevent text from appearing too abruptly
            start_time = max(0.5, start_time)
            end_time = min(total_duration - 0.5, end_time)
            
            subtitles.append((start_time, end_time, sentence))
        
        return subtitles

    @staticmethod
    def _format_time(seconds: float) -> str:
        """Format seconds to SRT time format (HH:MM:SS,mmm)"""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        millis = int((seconds % 1) * 1000)
        
        return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"

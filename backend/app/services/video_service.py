"""
Video Service - Generates MP4 videos with subtitles and watermarks
"""
import logging
import os
from pathlib import Path
from typing import Optional
import random
from datetime import datetime

logger = logging.getLogger(__name__)


class VideoService:
    # Video settings
    WIDTH = 1080
    HEIGHT = 1920
    FPS = 24
    
    # Color gradients for background
    GRADIENTS = [
        {"start": (255, 107, 107), "end": (255, 193, 7)},    # Red to Orange
        {"start": (103, 58, 183), "end": (63, 81, 181)},     # Purple to Blue
        {"start": (76, 175, 80), "end": (56, 142, 60)},      # Green shades
        {"start": (233, 30, 99), "end": (156, 39, 176)},     # Pink to Purple
        {"start": (0, 150, 136), "end": (0, 121, 107)},      # Teal shades
    ]

    @staticmethod
    def generate_video(
        script: str,
        audio_path: str,
        subtitle_path: str,
        output_path: str,
        duration: int,
        topic: str = "Content"
    ) -> str:
        """
        Generate a complete video with audio, subtitles, and watermark
        
        Args:
            script: The script text
            audio_path: Path to voiceover audio
            subtitle_path: Path to subtitle file
            output_path: Where to save the video
            duration: Video duration in seconds
            topic: Topic for watermark
        
        Returns:
            Path to the generated video
        """
        try:
            return VideoService._generate_with_moviepy(
                script, audio_path, subtitle_path, output_path, duration, topic
            )
        except Exception as e:
            logger.error(f"Error generating video with MoviePy: {e}")
            # Fallback to dummy video generation
            return VideoService._generate_dummy_video(output_path, duration)

    @staticmethod
    def _generate_with_moviepy(
        script: str,
        audio_path: str,
        subtitle_path: str,
        output_path: str,
        duration: int,
        topic: str
    ) -> str:
        """Generate video using MoviePy"""
        try:
            from moviepy.editor import (
                ColorClip, TextClip, CompositeVideoClip, AudioFileClip, VideoFileClip, concatenate_videoclips
            )
            import numpy as np
            
            Path(output_path).parent.mkdir(parents=True, exist_ok=True)
            
            # Create gradient background
            gradient = VideoService._create_gradient_clip(duration)
            
            # Load or create audio
            if os.path.exists(audio_path):
                audio = AudioFileClip(audio_path)
                # Adjust duration to match audio
                duration = min(duration, audio.duration)
            else:
                audio = None
            
            # Trim gradient to match duration
            gradient = gradient.set_duration(duration)
            
            # Add subtitles if they exist
            if os.path.exists(subtitle_path):
                video = VideoService._add_subtitles(gradient, subtitle_path)
            else:
                video = gradient
            
            # Add watermark
            video = VideoService._add_watermark(video, topic)
            
            # Add audio
            if audio:
                video = video.set_audio(audio)
            
            # Write video file
            video.write_videofile(output_path, fps=VideoService.FPS, verbose=False, logger=None)
            
            logger.info(f"Generated video: {output_path}")
            return output_path
        except ImportError:
            logger.warning("MoviePy not installed")
            return VideoService._generate_dummy_video(output_path, duration)

    @staticmethod
    def _create_gradient_clip(duration: int):
        """Create a gradient background clip"""
        try:
            from moviepy.editor import VideoClip
            import numpy as np
            
            gradient = random.choice(VideoService.GRADIENTS)
            start_color = np.array(gradient["start"], dtype=np.uint8)
            end_color = np.array(gradient["end"], dtype=np.uint8)
            
            def make_frame(t):
                # Linear interpolation from start to end color
                progress = t / duration if duration > 0 else 0
                frame_color = start_color * (1 - progress) + end_color * progress
                frame = np.tile(frame_color, (VideoService.HEIGHT, VideoService.WIDTH, 1))
                return frame.astype(np.uint8)
            
            clip = VideoClip(make_frame, duration=duration)
            clip = clip.set_size((VideoService.WIDTH, VideoService.HEIGHT))
            return clip
        except Exception as e:
            logger.error(f"Error creating gradient clip: {e}")
            raise

    @staticmethod
    def _add_subtitles(video, subtitle_path: str):
        """Add subtitles to video from SRT file"""
        try:
            from moviepy.editor import TextClip, CompositeVideoClip
            
            subtitles = VideoService._parse_srt(subtitle_path)
            clips = [video]
            
            for start, end, text in subtitles:
                # Wrap text if too long
                wrapped_text = VideoService._wrap_text(text, max_chars=30)
                
                txt_clip = TextClip(
                    wrapped_text,
                    fontsize=50,
                    color="white",
                    font="Arial-Bold",
                    method="caption",
                    size=(VideoService.WIDTH - 40, 200),
                    align="center",
                    stroke_color="black",
                    stroke_width=3
                )
                
                txt_clip = txt_clip.set_position(("center", VideoService.HEIGHT - 250))
                txt_clip = txt_clip.set_duration(end - start).set_start(start)
                clips.append(txt_clip)
            
            return CompositeVideoClip(clips, size=(VideoService.WIDTH, VideoService.HEIGHT))
        except Exception as e:
            logger.error(f"Error adding subtitles: {e}")
            return video

    @staticmethod
    def _add_watermark(video, topic: str):
        """Add watermark text at the bottom of video"""
        try:
            from moviepy.editor import TextClip
            
            watermark_text = f"YouTube Shorts • {datetime.now().strftime('%b %Y')}"
            
            txt_clip = TextClip(
                watermark_text,
                fontsize=30,
                color="white",
                font="Arial",
                method="caption",
                stroke_color="black",
                stroke_width=2
            )
            
            txt_clip = txt_clip.set_position(("center", VideoService.HEIGHT - 100))
            txt_clip = txt_clip.set_duration(video.duration)
            
            from moviepy.editor import CompositeVideoClip
            video = CompositeVideoClip([video, txt_clip], size=(VideoService.WIDTH, VideoService.HEIGHT))
            return video
        except Exception as e:
            logger.error(f"Error adding watermark: {e}")
            return video

    @staticmethod
    def _parse_srt(srt_path: str):
        """Parse SRT file and return list of (start, end, text) tuples"""
        subtitles = []
        
        try:
            with open(srt_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            blocks = content.strip().split('\n\n')
            
            for block in blocks:
                lines = block.strip().split('\n')
                if len(lines) >= 3:
                    try:
                        timing = lines[1].split(' --> ')
                        start = VideoService._time_to_seconds(timing[0].strip())
                        end = VideoService._time_to_seconds(timing[1].strip())
                        text = '\n'.join(lines[2:])
                        subtitles.append((start, end, text))
                    except (ValueError, IndexError):
                        continue
        except Exception as e:
            logger.error(f"Error parsing SRT file: {e}")
        
        return subtitles

    @staticmethod
    def _time_to_seconds(time_str: str) -> float:
        """Convert SRT time format to seconds"""
        parts = time_str.replace(',', '.').split(':')
        hours = int(parts[0])
        minutes = int(parts[1])
        seconds = float(parts[2])
        return hours * 3600 + minutes * 60 + seconds

    @staticmethod
    def _wrap_text(text: str, max_chars: int = 30) -> str:
        """Wrap text to fit on screen"""
        words = text.split()
        lines = []
        current_line = []
        
        for word in words:
            if len(' '.join(current_line + [word])) <= max_chars:
                current_line.append(word)
            else:
                if current_line:
                    lines.append(' '.join(current_line))
                current_line = [word]
        
        if current_line:
            lines.append(' '.join(current_line))
        
        return '\n'.join(lines)

    @staticmethod
    def _generate_dummy_video(output_path: str, duration: int) -> str:
        """Generate a dummy video file for testing"""
        try:
            from moviepy.editor import ColorClip, TextClip, CompositeVideoClip
            
            Path(output_path).parent.mkdir(parents=True, exist_ok=True)
            
            # Create a simple colored clip with text
            gradient = random.choice(VideoService.GRADIENTS)
            bg = ColorClip(size=(VideoService.WIDTH, VideoService.HEIGHT), color=gradient["start"])
            bg = bg.set_duration(duration)
            
            # Add text overlay
            txt = TextClip(
                "Generated Video\n(Dummy Mode)",
                fontsize=60,
                color="white",
                font="Arial-Bold",
                method="caption",
                stroke_color="black",
                stroke_width=3
            )
            txt = txt.set_position(("center", "center"))
            txt = txt.set_duration(duration)
            
            video = CompositeVideoClip([bg, txt], size=(VideoService.WIDTH, VideoService.HEIGHT))
            video.write_videofile(output_path, fps=VideoService.FPS, verbose=False, logger=None)
            
            logger.info(f"Generated dummy video: {output_path}")
            return output_path
        except Exception as e:
            logger.error(f"Error generating dummy video: {e}")
            # Create an empty MP4 file as last resort
            Path(output_path).parent.mkdir(parents=True, exist_ok=True)
            Path(output_path).touch()
            return output_path

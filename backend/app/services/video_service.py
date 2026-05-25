"""
Video Service - Generates MP4 videos with subtitles and watermarks
"""
import logging
import os
import shutil
import subprocess
from pathlib import Path
import random
from datetime import datetime

from app.config import VIDEO_PROVIDER
from app.services.luma_video_service import LumaVideoService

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
        if VIDEO_PROVIDER == "template":
            try:
                return VideoService._generate_template_video(
                    script, audio_path, subtitle_path, output_path, duration, topic
                )
            except Exception as e:
                logger.error(f"Error generating video with template renderer: {e}")

        if VIDEO_PROVIDER == "luma":
            try:
                return VideoService._generate_with_luma(
                    script, audio_path, subtitle_path, output_path, duration, topic
                )
            except Exception as e:
                logger.error(f"Error generating video with Luma: {e}")

        try:
            return VideoService._generate_with_moviepy(
                script, audio_path, subtitle_path, output_path, duration, topic
            )
        except Exception as e:
            logger.error(f"Error generating video with MoviePy: {e}")
            # Fallback to dummy video generation
            return VideoService._generate_dummy_video(output_path, duration, topic)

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
            return VideoService._generate_dummy_video(output_path, duration, topic)

    @staticmethod
    def _generate_with_luma(
        script: str,
        audio_path: str,
        subtitle_path: str,
        output_path: str,
        duration: int,
        topic: str,
    ) -> str:
        """Generate a base clip with Luma and compose it into the local short format."""
        luma_service = LumaVideoService()
        if not luma_service.enabled:
            raise RuntimeError("Luma API key is not configured")

        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        base_clip_path = os.path.join(Path(output_path).parent, "luma_source.mp4")
        prompt = VideoService._build_video_prompt(topic, script)
        luma_service.generate_video(prompt, base_clip_path)

        return VideoService._compose_external_video(
            source_video_path=base_clip_path,
            audio_path=audio_path,
            subtitle_path=subtitle_path,
            output_path=output_path,
            duration=duration,
        )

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
    def _build_video_prompt(topic: str, script: str) -> str:
        """Create a vertical-video prompt from the topic and script."""
        condensed_script = " ".join(script.split())
        condensed_script = condensed_script[:500]
        return (
            f"Cinematic vertical 9:16 short-form video about {topic}. "
            f"Use dynamic motion, strong scene changes, dramatic lighting, and social-media-ready framing. "
            f"Match this narration theme: {condensed_script}"
        )

    @staticmethod
    def _generate_template_video(
        script: str,
        audio_path: str,
        subtitle_path: str,
        output_path: str,
        duration: int,
        topic: str,
    ) -> str:
        """Generate a richer free local video using ffmpeg motion graphics."""
        ffmpeg_path = shutil.which("ffmpeg")
        if not ffmpeg_path:
            raise RuntimeError("ffmpeg is required for template video generation")

        Path(output_path).parent.mkdir(parents=True, exist_ok=True)

        gradient = random.choice(VideoService.GRADIENTS)
        bg_color = f"0x{gradient['start'][0]:02x}{gradient['start'][1]:02x}{gradient['start'][2]:02x}"
        accent_color = f"0x{gradient['end'][0]:02x}{gradient['end'][1]:02x}{gradient['end'][2]:02x}"
        safe_topic = VideoService._sanitize_drawtext(topic, "YouTube Shorts")
        hook_text = VideoService._sanitize_drawtext(VideoService._extract_hook(script), safe_topic)

        command = [
            ffmpeg_path,
            "-y",
            "-f",
            "lavfi",
            "-i",
            f"color=c={bg_color}:s={VideoService.WIDTH}x{VideoService.HEIGHT}:d={duration}:r={VideoService.FPS}",
        ]

        has_audio = audio_path and os.path.exists(audio_path)
        if has_audio:
            command.extend(["-i", audio_path])

        filter_parts = [
            "drawbox=x='-240+mod(t*220\\,(iw+480))':y=120:w=240:h=1680:color=white@0.06:t=fill",
            f"drawbox=x='iw-300-mod(t*160\\,(iw+360))':y=220:w=300:h=420:color={accent_color}@0.18:t=fill",
            "drawbox=x='(iw-840)/2+sin(t*0.9)*70':y='ih*0.14':w=840:h=150:color=black@0.16:t=fill",
            "drawbox=x='(iw-920)/2+cos(t*1.1)*40':y='ih*0.68':w=920:h=250:color=black@0.12:t=fill",
            "drawbox=x='120+sin(t*1.6)*40':y='ih*0.28+cos(t*0.7)*30':w=160:h=160:color=white@0.10:t=fill",
            f"drawbox=x='iw-260+cos(t*1.4)*35':y='ih*0.78+sin(t*0.8)*20':w=120:h=120:color={accent_color}@0.22:t=fill",
            "drawtext=text='AI SHORTS':fontcolor=white@0.92:fontsize=34:x='(w-text_w)/2':y='h*0.11'",
            f"drawtext=text='{safe_topic}':fontcolor=white:fontsize=64:x='(w-text_w)/2':y='h*0.18+sin(t*1.2)*10'",
            f"drawtext=text='{hook_text}':fontcolor=white@0.92:fontsize=38:x='(w-text_w)/2':y='h*0.74+cos(t*1.1)*8'",
        ]

        if subtitle_path and os.path.exists(subtitle_path):
            escaped_subtitle_path = VideoService._escape_ffmpeg_filter_path(subtitle_path)
            filter_parts.append(f"subtitles='{escaped_subtitle_path}'")

        command.extend(
            [
                "-vf",
                ",".join(filter_parts),
                "-r",
                str(VideoService.FPS),
                "-c:v",
                "libx264",
                "-pix_fmt",
                "yuv420p",
            ]
        )

        if has_audio:
            command.extend(["-map", "0:v:0", "-map", "1:a:0", "-c:a", "aac", "-shortest"])
        else:
            command.extend(["-t", str(duration)])

        command.append(output_path)

        try:
            subprocess.run(command, check=True, capture_output=True, text=True)
        except subprocess.CalledProcessError as e:
            if subtitle_path and os.path.exists(subtitle_path):
                logger.warning("Template ffmpeg filter failed with subtitles enabled, retrying without subtitles: %s", e.stderr)
                return VideoService._generate_template_video(script, audio_path, None, output_path, duration, topic)
            raise

        logger.info(f"Generated template video: {output_path}")
        return output_path

    @staticmethod
    def _compose_external_video(
        source_video_path: str,
        audio_path: str,
        subtitle_path: str,
        output_path: str,
        duration: int,
    ) -> str:
        """Loop and compose an AI-generated clip with local audio and subtitles using ffmpeg."""
        ffmpeg_path = shutil.which("ffmpeg")
        if not ffmpeg_path:
            raise RuntimeError("ffmpeg is required to compose AI-generated videos")

        subtitle_available = subtitle_path and os.path.exists(subtitle_path)

        try:
            VideoService._run_ffmpeg_compose(
                ffmpeg_path=ffmpeg_path,
                source_video_path=source_video_path,
                audio_path=audio_path,
                subtitle_path=subtitle_path if subtitle_available else None,
                output_path=output_path,
                duration=duration,
            )
        except subprocess.CalledProcessError as e:
            if subtitle_available:
                logger.warning("ffmpeg subtitle burn-in failed, retrying composition without subtitles: %s", e.stderr)
                VideoService._run_ffmpeg_compose(
                    ffmpeg_path=ffmpeg_path,
                    source_video_path=source_video_path,
                    audio_path=audio_path,
                    subtitle_path=None,
                    output_path=output_path,
                    duration=duration,
                )
            else:
                raise

        logger.info(f"Composed AI-generated video: {output_path}")
        return output_path

    @staticmethod
    def _run_ffmpeg_compose(
        ffmpeg_path: str,
        source_video_path: str,
        audio_path: str,
        subtitle_path: str | None,
        output_path: str,
        duration: int,
    ) -> None:
        """Run ffmpeg composition for a generated clip."""
        filter_parts = [
            f"scale={VideoService.WIDTH}:{VideoService.HEIGHT}:force_original_aspect_ratio=increase",
            f"crop={VideoService.WIDTH}:{VideoService.HEIGHT}",
        ]

        if subtitle_path:
            escaped_subtitle_path = VideoService._escape_ffmpeg_filter_path(subtitle_path)
            filter_parts.append(f"subtitles='{escaped_subtitle_path}'")

        command = [
            ffmpeg_path,
            "-y",
            "-stream_loop",
            "-1",
            "-i",
            source_video_path,
        ]

        has_audio = audio_path and os.path.exists(audio_path)
        if has_audio:
            command.extend(["-i", audio_path])

        command.extend(
            [
                "-vf",
                ",".join(filter_parts),
                "-r",
                str(VideoService.FPS),
                "-c:v",
                "libx264",
                "-pix_fmt",
                "yuv420p",
            ]
        )

        if has_audio:
            command.extend(["-map", "0:v:0", "-map", "1:a:0", "-c:a", "aac", "-shortest"])
        else:
            command.extend(["-t", str(duration)])

        command.append(output_path)
        subprocess.run(command, check=True, capture_output=True, text=True)

    @staticmethod
    def _escape_ffmpeg_filter_path(path: str) -> str:
        """Escape a path for ffmpeg filter syntax."""
        return path.replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")

    @staticmethod
    def _sanitize_drawtext(text: str, fallback: str) -> str:
        """Sanitize text for ffmpeg drawtext."""
        cleaned = " ".join((text or "").split()).strip()
        if not cleaned:
            cleaned = fallback
        cleaned = cleaned[:80]
        return (
            cleaned
            .replace("\\", "\\\\")
            .replace(":", r"\:")
            .replace(",", r"\,")
            .replace("'", r"\'")
            .replace("%", r"\%")
            .replace("[", r"\[")
            .replace("]", r"\]")
        )

    @staticmethod
    def _extract_hook(script: str) -> str:
        """Extract a short hook line from the script."""
        cleaned = " ".join(script.split()).strip()
        if not cleaned:
            return "Watch till the end"

        for separator in [".", "!", "?", "[PAUSE]"]:
            if separator in cleaned:
                candidate = cleaned.split(separator)[0].strip()
                if candidate:
                    return candidate[:60]

        return cleaned[:60]

    @staticmethod
    def _generate_dummy_video(output_path: str, duration: int, topic: str = "Content") -> str:
        """Generate a dummy video file for testing"""
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)

        ffmpeg_path = shutil.which("ffmpeg")
        if ffmpeg_path:
            try:
                gradient = random.choice(VideoService.GRADIENTS)
                color = f"0x{gradient['start'][0]:02x}{gradient['start'][1]:02x}{gradient['start'][2]:02x}"
                accent = f"0x{gradient['end'][0]:02x}{gradient['end'][1]:02x}{gradient['end'][2]:02x}"
                safe_topic = "".join(ch for ch in topic if ch.isalnum() or ch in (" ", "-", "_")).strip()
                if not safe_topic:
                    safe_topic = "YouTube Shorts"

                filter_chain = (
                    "drawbox=x='mod(t*180,iw+420)-420':y=180:w=360:h=360:"
                    "color=white@0.10:t=fill,"
                    "drawbox=x='iw-mod(t*140,iw+320)':y=1180:w=280:h=280:"
                    f"color={accent}@0.22:t=fill,"
                    "drawbox=x='(iw-860)/2+sin(t*1.4)*90':y='h-430+cos(t*1.1)*28':w=860:h=220:"
                    "color=white@0.08:t=fill,"
                    "drawtext=text='Animated Preview':fontcolor=white:fontsize=72:"
                    "x='(w-text_w)/2':y='h*0.38+sin(t*1.3)*18',"
                    f"drawtext=text='{safe_topic}':fontcolor=white:fontsize=42:"
                    "x='(w-text_w)/2':y='h*0.50',"
                    "drawtext=text='Fallback render mode':fontcolor=white@0.88:fontsize=34:"
                    "x='(w-text_w)/2':y='h*0.56'"
                )

                subprocess.run(
                    [
                        ffmpeg_path,
                        "-y",
                        "-f",
                        "lavfi",
                        "-i",
                        f"color=c={color}:s={VideoService.WIDTH}x{VideoService.HEIGHT}:d={duration}:r={VideoService.FPS}",
                        "-vf",
                        filter_chain,
                        "-c:v",
                        "libx264",
                        "-pix_fmt",
                        "yuv420p",
                        output_path,
                    ],
                    check=True,
                    capture_output=True,
                    text=True,
                )

                logger.info(f"Generated dummy video with ffmpeg: {output_path}")
                return output_path
            except Exception as e:
                logger.error(f"Error generating dummy video with ffmpeg: {e}")

        try:
            from moviepy.editor import ColorClip, TextClip, CompositeVideoClip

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
            raise RuntimeError("Failed to generate fallback video") from e

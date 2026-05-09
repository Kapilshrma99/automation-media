"""
AI Service for script generation
Supports both real Google Gemini API and dummy fallback
"""
import os
from typing import Optional
import logging

logger = logging.getLogger(__name__)


class AIService:
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key
        self.use_dummy = not api_key or api_key == ""

    def generate_script(
        self, topic: str, tone: str = "motivational", duration: int = 30
    ) -> str:
        """
        Generate a short script for YouTube Shorts
        
        Args:
            topic: The topic for the short
            tone: The tone (motivational, funny, educational, tech_news)
            duration: Duration in seconds (affects script length)
        
        Returns:
            Generated script text
        """
        if self.use_dummy:
            return self._generate_dummy_script(topic, tone, duration)
        
        try:
            return self._generate_real_script(topic, tone, duration)
        except Exception as e:
            logger.error(f"Error generating script with OpenAI: {e}")
            logger.info("Falling back to dummy script")
            return self._generate_dummy_script(topic, tone, duration)

    def _generate_real_script(self, topic: str, tone: str, duration: int) -> str:
        """Generate script using Google Gemini API"""
        try:
            import google.generativeai as genai
            genai.configure(api_key=self.api_key)
            
            model = genai.GenerativeModel('gemini-pro')
            
            prompt = f"""Create a short, engaging YouTube Shorts script about: {topic}
            
Tone: {tone}
Duration: {duration} seconds (typically 60-80 words for {duration} seconds at natural speech pace)

Requirements:
- Start with a hook to grab attention in the first 2 seconds
- Make it conversational and natural
- Add [PAUSE] markers where natural pauses would occur
- End with a call to action or memorable statement
- Keep language simple and punchy

Generate ONLY the script text, no other commentary."""

            response = model.generate_content(prompt)
            return response.text.strip()
        except ImportError:
            logger.warning("Google Generative AI library not installed, using dummy script")
            return self._generate_dummy_script(topic, tone, duration)

    def _generate_dummy_script(self, topic: str, tone: str, duration: int) -> str:
        """Generate a dummy script for testing"""
        scripts = {
            "motivational": f"""Hey, what if I told you that {topic} can change your life?

Most people don't realize that the key to {topic} is consistency.

You don't need to be perfect. You just need to start today.

Take action now. Your future self will thank you for it.

What will you do in the next 24 hours? Let me know in the comments! 🚀""",
            
            "funny": f"""So apparently {topic} is a thing now...

And I am absolutely losing it! [PAUSE]

This is either genius or completely ridiculous, and honestly, I can't tell which.

Did anyone else know about this? Share your thoughts! 😂""",
            
            "educational": f"""Let's talk about {topic} - here's what you need to know:

First, understand that {topic} has changed the way we work.

Second, the statistics are shocking: experts say adoption is growing 40% annually.

Finally, here's how you can get started today.

Want to learn more? Drop a comment below! 📚""",
            
            "tech_news": f"""Breaking: {topic} just happened and it's HUGE!

This changes everything we thought we knew.

Here's why this matters to YOU: [PAUSE]

The implications are still unfolding, but one thing is clear: the future is now.

What do you think? Share your take below! 🔥"""
        }
        
        return scripts.get(tone, scripts["motivational"])

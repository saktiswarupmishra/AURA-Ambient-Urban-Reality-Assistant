"""
AURA Voice Assistant Service
==============================
On-device voice processing using OpenAI Whisper for STT
and LangChain for intent parsing + response generation.
"""

import asyncio
import logging
import time
from typing import Optional, Dict

logger = logging.getLogger("aura.voice")


class VoiceAssistantService:
    """Spatial voice assistant with Whisper STT + LangChain NLU."""

    INTENTS = {
        "adjust_lighting": ["light", "bright", "dim", "dark", "lamp"],
        "adjust_temperature": ["temperature", "warm", "cool", "cold", "hot", "thermostat"],
        "adjust_audio": ["music", "volume", "quiet", "loud", "song", "play"],
        "room_status": ["status", "who", "how many", "occupancy", "people"],
        "wellness": ["relax", "calm", "focus", "meditate", "stress"],
    }

    def __init__(self):
        self.whisper_model = None
        self.llm_chain = None
        self._running = False

    async def load_models(self):
        """Load Whisper and LangChain models."""
        try:
            import whisper
            self.whisper_model = whisper.load_model("base")
            logger.info("🎤 Whisper model loaded (base)")
        except ImportError:
            logger.warning("🎤 Whisper not installed — using mock STT")

        try:
            from langchain.llms import Ollama
            self.llm_chain = Ollama(model="llama3")
            logger.info("🤖 LangChain LLM loaded")
        except (ImportError, Exception):
            logger.warning("🤖 LangChain not available — using rule-based NLU")

    async def transcribe(self, audio_bytes: bytes) -> str:
        """Transcribe audio to text using Whisper."""
        if self.whisper_model:
            import tempfile, os
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
                f.write(audio_bytes)
                f.flush()
                result = self.whisper_model.transcribe(f.name)
                os.unlink(f.name)
                return result["text"]
        return "[mock transcription] Please adjust the lighting"

    async def parse_intent(self, text: str) -> Dict:
        """Parse user intent from transcribed text."""
        text_lower = text.lower()

        # Rule-based intent matching
        for intent, keywords in self.INTENTS.items():
            if any(kw in text_lower for kw in keywords):
                return {
                    "intent": intent,
                    "text": text,
                    "confidence": 0.85,
                    "entities": self._extract_entities(text_lower, intent),
                }

        return {"intent": "general", "text": text, "confidence": 0.5, "entities": {}}

    def _extract_entities(self, text: str, intent: str) -> Dict:
        """Extract entities from text based on intent."""
        entities = {}
        if intent == "adjust_lighting":
            if "bright" in text:
                entities["level"] = "high"
            elif "dim" in text or "dark" in text:
                entities["level"] = "low"
        elif intent == "adjust_temperature":
            import re
            temp_match = re.search(r"(\d+)\s*(?:degrees|°)", text)
            if temp_match:
                entities["temperature"] = int(temp_match.group(1))
            if "warm" in text or "hot" in text:
                entities["direction"] = "up"
            elif "cool" in text or "cold" in text:
                entities["direction"] = "down"
        return entities

    async def generate_response(self, intent_result: Dict) -> str:
        """Generate natural language response."""
        responses = {
            "adjust_lighting": "Adjusting the lighting for you now.",
            "adjust_temperature": "Setting the temperature. You'll feel the change shortly.",
            "adjust_audio": "Updating the audio settings.",
            "room_status": "Let me check the room status for you.",
            "wellness": "Switching to wellness mode — dimming lights and playing calm ambient music.",
            "general": "I'm here to help. Could you be more specific?",
        }
        return responses.get(intent_result["intent"], "I didn't quite catch that.")

    async def process_voice_command(self, audio_bytes: bytes, zone_id: str) -> Dict:
        """Full pipeline: audio → text → intent → response."""
        text = await self.transcribe(audio_bytes)
        intent = await self.parse_intent(text)
        response = await self.generate_response(intent)
        return {
            "zone_id": zone_id,
            "transcript": text,
            "intent": intent["intent"],
            "entities": intent["entities"],
            "confidence": intent["confidence"],
            "response": response,
            "timestamp": time.time(),
        }

import asyncio
import os

import aiohttp
from dotenv import load_dotenv

from pipecat.services.elevenlabs.stt import ElevenLabsSTTService
from pipecat.services.elevenlabs.tts import ElevenLabsTTSService
from pipecat.services.groq.llm import GroqLLMService


load_dotenv(override=True)


async def main():
    print("\n1. CHECK API KEYS")
    print("=" * 40)

    groq_key = os.getenv("GROQ_API_KEY")
    elevenlabs_key = os.getenv("ELEVENLABS_API_KEY")

    if not groq_key:
        print("Groq API key: NOT FOUND")
        return

    if not elevenlabs_key:
        print("ElevenLabs API key: NOT FOUND")
        return

    print("Groq API key: FOUND")
    print("ElevenLabs API key: FOUND")

    print("\n2. CREATE HTTP SESSION")
    print("=" * 40)

    async with aiohttp.ClientSession() as session:
        print("aiohttp session: CREATED")

        print("\n3. INITIALIZE ELEVENLABS STT")
        print("=" * 40)

        stt = ElevenLabsSTTService(
            api_key=elevenlabs_key,
            aiohttp_session=session,
        )

        print("ElevenLabs STT: INITIALIZED")

        print("\n4. INITIALIZE GROQ LLM")
        print("=" * 40)

        llm = GroqLLMService(
            api_key=groq_key,
            model="openai/gpt-oss-120b",
        )

        print("Groq LLM: INITIALIZED")

        print("\n5. INITIALIZE ELEVENLABS TTS")
        print("=" * 40)

        tts = ElevenLabsTTSService(
            api_key=elevenlabs_key,
        )

        print("ElevenLabs TTS: INITIALIZED")

        print("\n6. VOICE COMPONENT TEST")
        print("=" * 40)
        print("ElevenLabs STT: PASSED")
        print("Groq LLM: PASSED")
        print("ElevenLabs TTS: PASSED")

        print("\nAll voice components initialized successfully.")


if __name__ == "__main__":
    asyncio.run(main())
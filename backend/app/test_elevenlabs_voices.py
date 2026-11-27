import asyncio
import os

import aiohttp
from dotenv import load_dotenv


load_dotenv(override=True)


async def main():
    api_key = os.getenv("ELEVENLABS_API_KEY")

    if not api_key:
        print("ELEVENLABS_API_KEY: NOT FOUND")
        return

    print("ELEVENLABS_API_KEY: FOUND")
    print("\nFetching available ElevenLabs voices...")
    print("=" * 50)

    url = "https://api.elevenlabs.io/v1/voices"

    headers = {
        "xi-api-key": api_key,
    }

    async with aiohttp.ClientSession() as session:
        async with session.get(url, headers=headers) as response:

            print(f"HTTP status: {response.status}")

            if response.status != 200:
                print("\nFailed to fetch voices.")
                print(await response.text())
                return

            data = await response.json()

    voices = data.get("voices", [])

    if not voices:
        print("\nNo voices were returned.")
        return

    print(f"\nFound {len(voices)} ElevenLabs voices.\n")

    for index, voice in enumerate(voices, start=1):
        print(f"{index}. {voice.get('name')}")
        print(f"   Voice ID: {voice.get('voice_id')}")
        print(f"   Category: {voice.get('category')}")
        print()


if __name__ == "__main__":
    asyncio.run(main())
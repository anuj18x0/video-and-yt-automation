import asyncio
import edge_tts

async def generate_voice(script_text, output_path):
    communicate = edge_tts.Communicate(script_text, "en-US-BrianNeural")
    await communicate.save(output_path)

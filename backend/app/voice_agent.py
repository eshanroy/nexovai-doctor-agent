import os

from pipecat.frames.frames import EndFrame
from pipecat.pipeline.pipeline import Pipeline
from pipecat.pipeline.runner import PipelineRunner
from pipecat.pipeline.task import PipelineParams, PipelineTask
from pipecat.services.elevenlabs.stt import ElevenLabsSTTService
from pipecat.services.elevenlabs.tts import ElevenLabsTTSService
from pipecat.services.groq.llm import GroqLLMService
from pipecat.transports.base_transport import TransportParams
from pipecat.transports.smallwebrtc.transport import SmallWebRTCTransport

from .config import ELEVENLABS_API_KEY, GROQ_API_KEY


async def create_voice_pipeline(webrtc_connection):
    transport = SmallWebRTCTransport(
        params=TransportParams(
            audio_in_enabled=True,
            audio_out_enabled=True,
        ),
        webrtc_connection=webrtc_connection,
    )

    stt = ElevenLabsSTTService(
        api_key=ELEVENLABS_API_KEY,
    )

    llm = GroqLLMService(
        api_key=GROQ_API_KEY,
        model="llama-3.3-70b-versatile",
    )

    tts = ElevenLabsTTSService(
        api_key=ELEVENLABS_API_KEY,
    )

    pipeline = Pipeline(
        [
            transport.input(),
            stt,
            llm,
            tts,
            transport.output(),
        ]
    )

    task = PipelineTask(
        pipeline,
        params=PipelineParams(
            enable_metrics=True,
            enable_usage_metrics=True,
        ),
    )

    return transport, task


async def run_voice_agent(webrtc_connection):
    transport, task = await create_voice_pipeline(
        webrtc_connection
    )

    runner = PipelineRunner()

    await runner.run(task)

    await task.queue_frame(EndFrame())
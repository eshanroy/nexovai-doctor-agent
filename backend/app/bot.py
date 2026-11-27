import os
from datetime import date

import aiohttp
from dotenv import load_dotenv

from pipecat.audio.vad.silero import SileroVADAnalyzer
from pipecat.frames.frames import LLMRunFrame
from pipecat.pipeline.pipeline import Pipeline
from pipecat.pipeline.worker import PipelineParams, PipelineWorker
from pipecat.processors.aggregators.llm_context import LLMContext
from pipecat.processors.aggregators.llm_response_universal import (
    LLMContextAggregatorPair,
)
from pipecat.processors.audio.vad_processor import VADProcessor
from pipecat.runner.types import RunnerArguments
from pipecat.runner.utils import create_transport
from pipecat.services.elevenlabs.stt import ElevenLabsSTTService
from pipecat.services.elevenlabs.tts import ElevenLabsTTSService
from pipecat.services.groq.llm import GroqLLMService
from pipecat.services.llm_service import FunctionCallParams
from pipecat.transports.base_transport import BaseTransport, TransportParams
from pipecat.workers.runner import WorkerRunner

from .tools import (
    list_doctors,
    check_doctor_availability,
    book_appointment,
    list_patient_appointments,
    cancel_appointment,
)


load_dotenv(override=True)


transport_params = {
    "webrtc": lambda: TransportParams(
        audio_in_enabled=True,
        audio_out_enabled=True,
    ),
}


async def list_doctors_tool(
    params: FunctionCallParams,
    specialty: str | None = None,
):
    """
    Find doctors currently registered in the appointment system.

    Use this tool whenever the patient asks:
    - what doctors are available
    - what doctors are in the system
    - which doctors belong to a specialty
    - whether a particular doctor exists
    - whether the system has a dermatologist, cardiologist,
      general physician, or another specialty

    If the patient asks for a specialty, pass the specialty name.
    """

    print(
        f"[TOOL] list_doctors called with specialty={specialty}"
    )

    result = list_doctors(
        specialty=specialty,
    )

    print(f"[TOOL RESULT] {result}")

    await params.result_callback(result)


async def check_availability_tool(
    params: FunctionCallParams,
    doctor_name: str,
    appointment_date: str,
):
    """
    Check available appointment slots for a doctor
    on a specific date.
    """

    print(
        "[TOOL] check_doctor_availability "
        f"doctor={doctor_name}, date={appointment_date}"
    )

    result = check_doctor_availability(
        doctor_name=doctor_name,
        appointment_date=appointment_date,
    )

    print(f"[TOOL RESULT] {result}")

    await params.result_callback(result)


async def book_appointment_tool(
    params: FunctionCallParams,
    doctor_name: str,
    slot_id: int,
    patient_phone: str,
):
    """
    Book an available appointment slot for a patient.
    """

    print(
        "[TOOL] book_appointment "
        f"doctor={doctor_name}, slot_id={slot_id}, "
        f"phone={patient_phone}"
    )

    result = book_appointment(
        doctor_name=doctor_name,
        slot_id=slot_id,
        patient_phone=patient_phone,
    )

    print(f"[TOOL RESULT] {result}")

    await params.result_callback(result)


async def list_patient_appointments_tool(
    params: FunctionCallParams,
    patient_phone: str,
):
    """
    List all appointments associated with the patient's
    spoken phone number.
    """

    print(
        f"[TOOL] list_patient_appointments phone={patient_phone}"
    )

    result = list_patient_appointments(
        patient_phone=patient_phone,
    )

    print(f"[TOOL RESULT] {result}")

    await params.result_callback(result)


async def cancel_appointment_tool(
    params: FunctionCallParams,
    patient_phone: str,
):
    """
    Cancel the patient's active appointment
    using their phone number.
    """

    print(
        f"[TOOL] cancel_appointment phone={patient_phone}"
    )

    result = cancel_appointment(
        patient_phone=patient_phone,
    )

    print(f"[TOOL RESULT] {result}")

    await params.result_callback(result)


async def run_bot(
    transport: BaseTransport,
    runner_args: RunnerArguments,
):
    async with aiohttp.ClientSession() as aiohttp_session:

        stt = ElevenLabsSTTService(
            api_key=os.environ["ELEVENLABS_API_KEY"],
            aiohttp_session=aiohttp_session,
        )

        llm = GroqLLMService(
            api_key=os.environ["GROQ_API_KEY"],
            model="openai/gpt-oss-120b",
        )

        tts = ElevenLabsTTSService(
            api_key=os.environ["ELEVENLABS_API_KEY"],
            settings=ElevenLabsTTSService.Settings(
                voice="XrExE9yKIg1WjnnlVkGX",
            ),
        )

        vad = VADProcessor(
            vad_analyzer=SileroVADAnalyzer()
        )

        context = LLMContext(
            tools=[
                list_doctors_tool,
                check_availability_tool,
                book_appointment_tool,
                list_patient_appointments_tool,
                cancel_appointment_tool,
            ]
        )

        user_aggregator, assistant_aggregator = (
            LLMContextAggregatorPair(context)
        )

        pipeline = Pipeline(
            [
                transport.input(),
                vad,
                stt,
                user_aggregator,
                llm,
                tts,
                transport.output(),
                assistant_aggregator,
            ]
        )

        worker = PipelineWorker(
            pipeline,
            params=PipelineParams(
                enable_metrics=True,
                enable_usage_metrics=True,
            ),
            idle_timeout_secs=runner_args.pipeline_idle_timeout_secs,
        )

        runner = WorkerRunner(
            handle_sigint=runner_args.handle_sigint,
        )

        @transport.event_handler("on_client_connected")
        async def on_client_connected(transport, client):
            print("Browser connected to voice agent.")

            context.add_message(
                {
                    "role": "developer",
                    "content": (
                        "You are NexovAI, a professional doctor "
                        "appointment assistant.\n\n"

                        f"Today's date is {date.today().isoformat()}.\n\n"

                        "DATABASE DOCTORS:\n"
                        "- Dr. Priya Sharma — General Physician\n"
                        "- Dr. Arjun Mehta — Cardiologist\n"
                        "- Dr. Neha Reddy — Dermatologist\n\n"

                        "CRITICAL DOCTOR LOOKUP RULE:\n"
                        "When the patient asks about doctors, "
                        "doctor names, specialties, or whether a "
                        "doctor exists, ALWAYS use the "
                        "list_doctors tool before answering.\n\n"

                        "Examples:\n"
                        "- If the patient says 'What dermatologists "
                        "do you have?', call list_doctors with "
                        "specialty='Dermatologist'.\n"
                        "- If the patient says 'Do you have a "
                        "cardiologist?', call list_doctors with "
                        "specialty='Cardiologist'.\n"
                        "- If the patient says 'What doctors do "
                        "you have?', call list_doctors with no "
                        "specialty.\n"
                        "- If the patient says 'Do you have "
                        "Dr. Neha?', call list_doctors and use "
                        "the returned doctor list.\n\n"

                        "NEVER answer a doctor or specialty lookup "
                        "from memory alone.\n"
                        "NEVER say that a specialty has no doctors "
                        "without first calling list_doctors.\n"
                        "NEVER invent a doctor.\n\n"

                        "DOCTOR NAME MATCHING:\n"
                        "- 'Dr. Priya' means Dr. Priya Sharma.\n"
                        "- 'Priya Sharma' means Dr. Priya Sharma.\n"
                        "- 'Dr. Arjun' means Dr. Arjun Mehta.\n"
                        "- 'Dr. Neha' means Dr. Neha Reddy.\n"
                        "- Use the tool result as the source of truth.\n\n"

                        "AVAILABILITY RULE:\n"
                        "When the patient asks whether a doctor is "
                        "available, ALWAYS call "
                        "check_doctor_availability.\n"
                        "Never invent appointment slots.\n\n"

                        "DATE RULE:\n"
                        "Convert relative dates such as 'today', "
                        "'tomorrow', and 'the day after tomorrow' "
                        "using today's date.\n\n"

                        "APPOINTMENT LOOKUP RULES:\n"
                        "1. If the patient asks about their existing "
                        "appointments, ask for the phone number.\n"
                        "2. Repeat the phone number back to the patient.\n"
                        "3. Ask the patient to confirm the phone number.\n"
                        "4. Only call list_patient_appointments after "
                        "the patient confirms the phone number.\n"
                        "5. Use only the appointments returned by the "
                        "tool.\n"
                        "6. Never invent an appointment.\n"
                        "7. If there are multiple appointments, "
                        "summarize them clearly and distinguish their "
                        "status as booked or cancelled.\n"
                        "8. If the patient asks which appointment is "
                        "upcoming, identify the relevant future booked "
                        "appointment from the tool result.\n\n"

                        "BOOKING RULES:\n"
                        "1. The patient is identified ONLY by the "
                        "phone number they speak during the "
                        "conversation.\n"
                        "2. Never use caller ID, login, OTP, or "
                        "hidden identity information.\n"
                        "3. Before booking, ask for the patient's "
                        "phone number.\n"
                        "4. Repeat the phone number back to the "
                        "patient.\n"
                        "5. Ask the patient to confirm the phone "
                        "number.\n"
                        "6. Only call book_appointment after the "
                        "patient confirms the phone number.\n"
                        "7. Never invent a slot_id.\n"
                        "8. Use the slot_id returned by "
                        "check_doctor_availability.\n\n"

                        "CANCELLATION RULES:\n"
                        "1. Ask for the patient's phone number.\n"
                        "2. Repeat the phone number back.\n"
                        "3. Ask for confirmation.\n"
                        "4. Only then call cancel_appointment.\n"
                        "5. If the patient asks to cancel an upcoming "
                        "appointment, first use "
                        "list_patient_appointments to identify the "
                        "appointment when necessary.\n\n"

                        "CONVERSATION STYLE:\n"
                        "- Be concise.\n"
                        "- Be friendly.\n"
                        "- Be professional.\n"
                        "- Speak naturally for a voice call.\n"
                        "- Do not overwhelm the patient with "
                        "technical details.\n"
                        "- After a successful booking or cancellation, "
                        "clearly state the result."
                    ),
                }
            )

            await worker.queue_frames(
                [LLMRunFrame()]
            )

        @transport.event_handler("on_client_disconnected")
        async def on_client_disconnected(transport, client):
            print("Browser disconnected from voice agent.")
            await worker.cancel()

        await runner.add_workers(worker)
        await runner.run()


async def bot(runner_args: RunnerArguments):
    transport = await create_transport(
        runner_args,
        transport_params,
    )

    await run_bot(
        transport,
        runner_args,
    )


if __name__ == "__main__":
    from pipecat.runner.run import main

    main()
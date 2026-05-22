# agent.py
import asyncio, traceback, time, os, logging
from videosdk.agents import (
    Agent, AgentSession, Pipeline,
    JobContext, RoomOptions, WorkerJob, Options
)
from videosdk.plugins.deepgram import DeepgramSTT
from videosdk.plugins.anthropic import AnthropicLLM     # ✅ official plugin
from videosdk.plugins.elevenlabs import ElevenLabsTTS
# from videosdk.plugins.google import GoogleTTS, GoogleVoiceConfig
from videosdk.plugins.silero import SileroVAD
# from videosdk.plugins.turn_detector import TurnDetector, pre_download_model
from dotenv import load_dotenv

from prompts import SYSTEM_PROMPT
from language_detect import detect_language, get_greeting
from crm import save_result
from llm import get_call_summary

logging.basicConfig(level=logging.INFO)
load_dotenv()
# pre_download_model()

LEAD_STORE = {
    "+919669428739": {
        "name": "Rahul Sharma",
        "phone": "+919669428739",
        "company_name": "Prestige Realty",
        "interest": "3BHK apartment in Whitefield",
        "source": "housing.com",
    }
}

class RealEstateAgent(Agent):
    def __init__(self, lead: dict):
        self.lead = lead
        self.language = "en"
        self.language_detected = False
        self.call_start = time.time()
        self.history = []

        system = SYSTEM_PROMPT.format(
            company_name=lead.get("company_name", "our company"),
            lead_name=lead.get("name", "there"),
            property_interest=lead.get("interest", "your property"),
            language="English",
        )
        super().__init__(instructions=system)

    # async def on_enter(self) -> None:
    #     greeting = get_greeting(self.language, self.lead)
    #     await self.session.say(greeting)

    async def on_enter(self) -> None:
        try:
            greeting = get_greeting(self.language, self.lead)
            if not greeting:
                greeting = f"Hello {self.lead.get('name', 'there')}, this is calling from {self.lead.get('company_name')}."
            logging.info(f"[on_enter] Sending greeting: {greeting}")
            await self.session.say(greeting)
            logging.info("[on_enter] Greeting sent successfully")
        except Exception as e:
            logging.error(f"[on_enter] FAILED to send greeting: {e}")
            traceback.print_exc()

    async def on_user_speech_committed(self, message) -> None:
        text = message.content if hasattr(message, 'content') else str(message)
        if not self.language_detected and text:
            detected = detect_language(text)
            if detected != "en":
                self.language = detected
                self.language_detected = True
        self.history.append({"role": "user", "content": text})

    async def on_agent_speech_committed(self, message) -> None:
        text = message.content if hasattr(message, 'content') else str(message)
        self.history.append({"role": "assistant", "content": text})

    async def on_exit(self) -> None:
        await self.session.say("Goodbye! It was a pleasure speaking with you.")
        if self.history:
            summary = get_call_summary(self.history, self.lead)
            duration = int(time.time() - self.call_start)
            save_result(self.lead.get("phone", ""), summary, duration)


async def start_session(context: JobContext):
    caller = getattr(context, 'caller_id', None) or "+919669428739"
    lead = LEAD_STORE.get(caller, {
        "name": "there",
        "phone": caller,
        "company_name": "Prestige Realty",
        "interest": "property",
    })

    pipeline = Pipeline(
        stt=DeepgramSTT(
            api_key=os.getenv("DEEPGRAM_API_KEY"),
            model="nova-2",
            language="en-IN",
        ),
        llm=AnthropicLLM(                          # ✅ official plugin, no custom class needed
            model="claude-haiku-4-5-20251001",
            max_tokens=150,
            temperature=0.7,
        ),
        tts=ElevenLabsTTS(
            api_key=os.getenv("ELEVENLABS_API_KEY"),
            voice=os.getenv("ELEVENLABS_VOICE_EN", "ErXwobaYiN019PkySvjV"),
            model="eleven_flash_v2_5",
            # response_format="pcm_24000",
            # enable_streaming=True,
            # auto_mode=True,
        ),
        # tts=GoogleTTS(
        #     api_key=os.getenv("GOOGLE_API_KEY"),
        #     voice_config=GoogleVoiceConfig(
        #         languageCode="en-IN",
        #         name="en-IN-Chirp3-HD-Aoede",
        #         ssmlGender="FEMALE"
        #     ),
        # ),
        vad=SileroVAD(threshold=0.35),
        # turn_detector=TurnDetector(threshold=0.8),
    )

    session = AgentSession(
        agent=RealEstateAgent(lead=lead),
        pipeline=pipeline,
    )

    try:
        await context.connect()
        await session.start()
        await asyncio.Event().wait()
    except Exception as e:
        logging.error(f"[ERROR] {e}")
        traceback.print_exc()
    finally:
        await session.close()
        await context.shutdown()


def make_context() -> JobContext:
    return JobContext(room_options=RoomOptions())


if __name__ == "__main__":
    try:
        options = Options(
            agent_id="ag_f1h3gg",   # CRITICAL — must match Routing Rule
            register=True,                      # REQUIRED for telephony
            max_processes=10,
            # host="localhost",
            # port=8081,
        )
        job = WorkerJob(entrypoint=start_session, jobctx=make_context, options=options)
        job.start()
    except Exception as e:
        traceback.print_exc()
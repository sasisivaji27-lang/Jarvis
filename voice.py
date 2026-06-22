import io
from gtts import gTTS
from groq import Groq
from config import GROQ_API_KEY, STT_MODEL

_client = Groq(api_key=GROQ_API_KEY)

def transcribe(audio_bytes: bytes) -> str:
    audio_file = io.BytesIO(audio_bytes)
    audio_file.name = "audio.wav"
    result = _client.audio.transcriptions.create(
        model=STT_MODEL,
        file=audio_file,
    )
    return result.text

def speak(text: str, agent: str = "jarvis") -> bytes:
    # British English accent — closest to Jarvis, free, unlimited, cross-platform
    tts = gTTS(text=text, lang="en", tld="co.uk")
    buf = io.BytesIO()
    tts.write_to_fp(buf)
    buf.seek(0)
    return buf.read()

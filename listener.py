"""
Wake word listener — runs alongside app.py.
Toggle in the UI controls listening. Say "Jarvis" to activate.
Say "bye" or "go to sleep" to stop.
"""
import io
import os
import time
import subprocess
import numpy as np
import sounddevice as sd
from scipy.io.wavfile import write as wav_write
from brain import think
from memory import save_message, get_history
from voice import speak, transcribe

FLAG_FILE = "/tmp/jarvis_listening"
SAMPLE_RATE = 16000
CHUNK_SECONDS = 3
COMMAND_SECONDS = 6

SLEEP_PHRASES = ["bye", "goodbye", "go to sleep", "sleep", "shut down", "goodnight"]

def record(seconds: int) -> bytes:
    audio = sd.rec(int(seconds * SAMPLE_RATE), samplerate=SAMPLE_RATE, channels=1, dtype="int16")
    sd.wait()
    buf = io.BytesIO()
    wav_write(buf, SAMPLE_RATE, audio)
    return buf.getvalue()

def play(audio_bytes: bytes):
    with open("/tmp/jarvis_reply.wav", "wb") as f:
        f.write(audio_bytes)
    subprocess.run(["afplay", "/tmp/jarvis_reply.wav"])

def is_listening():
    return os.path.exists(FLAG_FILE)

def set_listening(active: bool):
    if active:
        open(FLAG_FILE, "w").close()
    elif os.path.exists(FLAG_FILE):
        os.remove(FLAG_FILE)

def is_sleep_command(text: str) -> bool:
    text = text.lower()
    return any(phrase in text for phrase in SLEEP_PHRASES)

def main():
    print("Jarvis listener ready. Toggle the switch in the UI to activate.")
    while True:
        try:
            if not is_listening():
                time.sleep(0.5)
                continue

            # Listening for wake word
            audio = record(CHUNK_SECONDS)
            text = transcribe(audio).strip()
            if not text:
                continue

            print(f"[heard] {text}")

            if "jarvis" not in text.lower():
                continue

            # Wake word detected
            print("[activated] Listening for command...")
            play(speak("Yes, sir?"))

            cmd_audio = record(COMMAND_SECONDS)
            command = transcribe(cmd_audio).strip()
            if not command:
                continue

            print(f"[command] {command}")

            # Check for sleep command
            if is_sleep_command(command):
                reply = "Goodnight, sir. Going to sleep."
                play(speak(reply))
                save_message("user", command)
                save_message("assistant", reply)
                set_listening(False)
                print("[sleeping] Toggle the switch to wake me again.")
                continue

            save_message("user", command)
            history = get_history(20)
            reply = think(history)
            save_message("assistant", reply)
            print(f"[jarvis] {reply}")
            play(speak(reply))

        except KeyboardInterrupt:
            print("\nJarvis listener stopped.")
            break
        except Exception as e:
            print(f"[error] {e}")
            time.sleep(1)

if __name__ == "__main__":
    main()

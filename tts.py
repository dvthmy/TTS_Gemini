"""
Gemini TTS — Text to Speech
Model: gemini-2.5-pro-preview-tts
Supports: single speaker, multi-speaker, style prompting

Usage:
    python tts.py --single
    python tts.py --multi
    python tts.py --styled
"""

import wave
import base64
import argparse
import requests

API_KEY = "sk-KYLmhE76UG35dgn3D1U20g"
BASE_URL = "https://generativelanguage.googleapis.com/v1beta/models"
MODEL = "gemini-2.5-pro-preview-tts"

VOICES = {
    "Zephyr"       : "Bright",
    "Puck"         : "Upbeat",
    "Charon"       : "Informative",
    "Kore"         : "Firm",
    "Fenrir"       : "Excitable",
    "Leda"         : "Youthful",
    "Orus"         : "Firm",
    "Aoede"        : "Breezy",
    "Callirrhoe"   : "Easy-going",
    "Autonoe"      : "Bright",
    "Enceladus"    : "Breathy",
    "Iapetus"      : "Clear",
    "Umbriel"      : "Easy-going",
    "Algieba"      : "Smooth",
    "Despina"      : "Smooth",
    "Erinome"      : "Clear",
    "Algenib"      : "Gravelly",
    "Rasalgethi"   : "Informative",
    "Laomedeia"    : "Upbeat",
    "Achernar"     : "Soft",
    "Alnilam"      : "Firm",
    "Schedar"      : "Even",
    "Gacrux"       : "Mature",
    "Pulcherrima"  : "Forward",
    "Achird"       : "Friendly",
    "Zubenelgenubi": "Casual",
    "Vindemiatrix" : "Gentle",
    "Sadachbia"    : "Lively",
    "Sadaltager"   : "Knowledgeable",
    "Sulafat"      : "Warm",
}


def save_wav(filename: str, pcm_data: bytes):
    with wave.open(filename, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(24000)
        wf.writeframes(pcm_data)
    print(f"Saved: {filename}")


def pick_voice() -> str:
    voice_list = list(VOICES.items())
    print("\nAvailable voices:")
    for i, (name, style) in enumerate(voice_list, 1):
        print(f"  {i:>2}. {name:<18} — {style}")

    while True:
        choice = input("\nPick a voice (number or name): ").strip()
        if choice.isdigit():
            idx = int(choice) - 1
            if 0 <= idx < len(voice_list):
                return voice_list[idx][0]
        elif choice in VOICES:
            return choice
        print(f"Invalid. Enter a number (1-{len(voice_list)}) or a voice name.")


# ─────────────────────────────────────────────
# 1. SINGLE SPEAKER
# ─────────────────────────────────────────────
def single_speaker(text: str, voice: str, output_file: str = "output_single.wav"):
    """Convert text to audio using one voice."""
    payload = {
        "contents": [{"parts": [{"text": text}]}],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {
                "voiceConfig": {
                    "prebuiltVoiceConfig": {"voiceName": voice}
                }
            }
        }
    }

    response = requests.post(
        f"{BASE_URL}/{MODEL}:generateContent?key={API_KEY}",
        json=payload
    )
    response.raise_for_status()

    audio_b64 = response.json()["candidates"][0]["content"]["parts"][0]["inlineData"]["data"]
    save_wav(output_file, base64.b64decode(audio_b64))


# ─────────────────────────────────────────────
# 2. MULTI SPEAKER
# ─────────────────────────────────────────────
def multi_speaker(text: str, speakers: dict, output_file: str = "output_multi.wav"):
    """
    Convert a dialogue script to audio with multiple voices.

    Args:
        text: Dialogue script. Speaker names must match keys in `speakers`.
              Example:
                "Alice: Hello, how are you?
                 Bob: I'm great, thanks!"
        speakers: Dict mapping character name to voice name.
              Example: {"Alice": "Aoede", "Bob": "Charon"}
        output_file: Output .wav filename
    """
    speaker_configs = [
        {
            "speaker": name,
            "voiceConfig": {
                "prebuiltVoiceConfig": {"voiceName": voice}
            }
        }
        for name, voice in speakers.items()
    ]

    payload = {
        "contents": [{"parts": [{"text": text}]}],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {
                "multiSpeakerVoiceConfig": {
                    "speakerVoiceConfigs": speaker_configs
                }
            }
        }
    }

    response = requests.post(
        f"{BASE_URL}/{MODEL}:generateContent?key={API_KEY}",
        json=payload
    )
    response.raise_for_status()

    audio_b64 = response.json()["candidates"][0]["content"]["parts"][0]["inlineData"]["data"]
    save_wav(output_file, base64.b64decode(audio_b64))


# ─────────────────────────────────────────────
# 3. STYLE PROMPTING
# ─────────────────────────────────────────────
def styled_speech(
    transcript: str,
    voice: str,
    style: str = None,
    output_file: str = "output_styled.wav"
):
    """
    Read text with a custom delivery style.

    Args:
        transcript: Text to read (audio tags supported, e.g. [excitedly])
        voice: Voice name
        style: Natural language style description, e.g. "excited news anchor"
        output_file: Output .wav filename
    """
    text = f"[{style}] {transcript}" if style else transcript
    single_speaker(text, voice=voice, output_file=output_file)


# ─────────────────────────────────────────────
# INTERACTIVE MODES
# ─────────────────────────────────────────────
def run_single():
    print("=== Single Speaker ===")
    text = input("Enter text: ").strip()
    if not text:
        print("No text provided.")
        return
    voice = pick_voice()
    output = input("Output filename (default: output_single.wav): ").strip() or "output_single.wav"
    if not output.endswith(".wav"):
        output += ".wav"
    print(f"\nGenerating with voice '{voice}'...")
    single_speaker(text, voice=voice, output_file=output)


def run_multi():
    print("=== Multi Speaker ===")
    print("Enter the dialogue. Use 'Name: line' format. Empty line to finish.")
    lines = []
    while True:
        line = input()
        if not line:
            break
        lines.append(line)
    text = "\n".join(lines)

    speaker_names = [l.split(":")[0].strip() for l in lines if ":" in l]
    speaker_names = list(dict.fromkeys(speaker_names))  # deduplicate, preserve order

    speakers = {}
    for name in speaker_names:
        print(f"\nAssign voice for '{name}':")
        speakers[name] = pick_voice()

    output = input("\nOutput filename (default: output_multi.wav): ").strip() or "output_multi.wav"
    if not output.endswith(".wav"):
        output += ".wav"
    print("\nGenerating...")
    multi_speaker(text, speakers=speakers, output_file=output)


def run_styled():
    print("=== Style Prompting ===")
    text = input("Enter text: ").strip()
    if not text:
        print("No text provided.")
        return
    voice = pick_voice()
    style = input("Enter style (e.g. 'excited news anchor', leave blank to skip): ").strip() or None
    output = input("Output filename (default: output_styled.wav): ").strip() or "output_styled.wav"
    if not output.endswith(".wav"):
        output += ".wav"
    print(f"\nGenerating with voice '{voice}'...")
    styled_speech(text, voice=voice, style=style, output_file=output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Gemini Text to Speech")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--single", action="store_true", help="Single voice speaker")
    group.add_argument("--multi",  action="store_true", help="Multi-speaker dialogue")
    group.add_argument("--styled", action="store_true", help="Single speaker with style prompting")

    args = parser.parse_args()

    if args.single:
        run_single()
    elif args.multi:
        run_multi()
    elif args.styled:
        run_styled()

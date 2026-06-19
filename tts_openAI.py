"""
Gemini TTS — Text to Speech qua LiteLLM Proxy
Model: gemini-2.5-pro-preview-tts
Supports: single speaker, multi-speaker, style prompting

Khác với gọi trực tiếp Gemini API:
  - API_KEY  : Virtual Key của LiteLLM (sk-...)
  - BASE_URL : LiteLLM proxy (không phải Google endpoint)
  - single/styled : dùng /v1/audio/speech (OpenAI format) → response là WAV binary
  - multi         : dùng Gemini pass-through → response là JSON base64 (giữ nguyên format Gemini)

Usage:
    python tts_litellm.py --single
    python tts_litellm.py --multi
    python tts_litellm.py --styled
"""

import wave
import base64
import argparse
import requests

# ─────────────────────────────────────────────
# CẤU HÌNH — chỉ thay đổi 2 dòng này so với bản gốc
# ─────────────────────────────────────────────
API_KEY  = "sk-KYLmhE76UG35dgn3D1U20g"        # LiteLLM Virtual Key
BASE_URL = "https://litellm.athena.tools"       # LiteLLM proxy (không phải Google)
MODEL    = "gemini-2.5-pro-preview-tts"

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


# ─────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────
def save_audio(filename: str, data: bytes):
    """Lưu file audio (WAV binary trả về từ LiteLLM)."""
    with open(filename, "wb") as f:
        f.write(data)
    print(f"Saved: {filename}")


def save_wav_from_pcm(filename: str, pcm_data: bytes):
    """Lưu raw PCM thành WAV — dùng cho multi-speaker (Gemini pass-through trả về PCM)."""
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
#    Endpoint : POST /v1/audio/speech  (OpenAI format)
#    Response : WAV binary (không cần decode base64)
# ─────────────────────────────────────────────
def single_speaker(text: str, voice: str, output_file: str = "output_single.wav"):
    """Convert text to audio using one voice."""
    response = requests.post(
        f"{BASE_URL}/v1/audio/speech",
        headers={
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json",
        },
        json={
            "model": MODEL,
            "input": text,
            "voice": voice,
        }
    )
    response.raise_for_status()

    # LiteLLM trả về WAV binary thẳng — không phải JSON
    save_audio(output_file, response.content)


# ─────────────────────────────────────────────
# 2. MULTI SPEAKER
#    Endpoint : POST /gemini/v1beta/models/{MODEL}:generateContent  (Gemini pass-through)
#    Response : JSON với audio base64 (giống Gemini native)
#    Lý do    : /v1/audio/speech chỉ hỗ trợ single speaker (chuẩn OpenAI)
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

    # Dùng Gemini pass-through — giữ nguyên format Gemini native
    response = requests.post(
        f"{BASE_URL}/gemini/v1beta/models/{MODEL}:generateContent",
        headers={
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json",
        },
        json=payload
    )
    response.raise_for_status()

    audio_b64 = response.json()["candidates"][0]["content"]["parts"][0]["inlineData"]["data"]
    save_wav_from_pcm(output_file, base64.b64decode(audio_b64))


# ─────────────────────────────────────────────
# 3. STYLE PROMPTING
#    Gọi single_speaker với text có thêm style tag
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
    speaker_names = list(dict.fromkeys(speaker_names))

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
    parser = argparse.ArgumentParser(description="Gemini TTS via LiteLLM Proxy")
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
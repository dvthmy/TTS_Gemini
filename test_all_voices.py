"""
Test all 30 Gemini TTS voices with the same sample text.
Each voice is saved as <VoiceName>.wav inside the 'voice_samples' folder.
"""

import os
import time
from tts_openAI import single_speaker, VOICES

SAMPLE_TEXT = """\
In the early days of artificial intelligence, scientists dreamed of machines that could \
understand and speak like humans. Decades of research, countless experiments, and millions \
of lines of code later, that dream is becoming a reality. Today, text-to-speech systems \
can capture nuance, emotion, and rhythm in ways that were unimaginable just ten years ago. \
From audiobooks to virtual assistants, the human voice — in all its warmth and complexity — \
is now something a machine can begin to truly express.\
"""

OUTPUT_DIR = "voice_samples"
os.makedirs(OUTPUT_DIR, exist_ok=True)

total = len(VOICES)
for i, (voice, style) in enumerate(VOICES.items(), 1):
    output_file = os.path.join(OUTPUT_DIR, f"{voice}.wav")
    print(f"[{i:>2}/{total}] {voice:<18} ({style}) ...")
    try:
        single_speaker(SAMPLE_TEXT, voice=voice, output_file=output_file)
    except Exception as e:
        print(f"  ERROR: {e}")
    time.sleep(0.5)

print(f"\nDone! All files saved to '{OUTPUT_DIR}/'")

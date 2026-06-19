"""
Feel Test — styled_speech trên nhiều giọng
Câu test: cảm xúc bất ngờ + phấn khích để đánh giá nhấn nhá

Usage:
    python test_feel.py
"""

import os
import time
from tts_openAI import styled_speech, VOICES

# ─── CẤU HÌNH ────────────────────────────────
TRANSCRIPT = "Wait... are you serious? That's incredible. I can't believe it."
STYLE      = "genuinely shocked and excited"
OUTPUT_DIR = "feel_samples"
# ─────────────────────────────────────────────

os.makedirs(OUTPUT_DIR, exist_ok=True)

voice_list = list(VOICES.keys())
total = len(voice_list)

print(f"Transcript : {TRANSCRIPT}")
print(f"Style      : {STYLE}")
print(f"Output     : {OUTPUT_DIR}/")
print(f"Voices     : {total}\n")

for i, voice in enumerate(sorted(voice_list), 1):
    output_file = os.path.join(OUTPUT_DIR, f"{voice}.wav")
    print(f"[{i:>2}/{total}] {voice:<20} ...", end=" ", flush=True)
    try:
        styled_speech(
            transcript=TRANSCRIPT,
            voice=voice,
            style=STYLE,
            output_file=output_file,
        )
        print("OK")
    except Exception as e:
        print(f"ERROR: {e}")
    time.sleep(0.5)

print(f"\nDone! Files saved to '{OUTPUT_DIR}/'")

# Gemini Text to Speech

Công cụ chuyển văn bản thành giọng nói sử dụng Gemini TTS API (`gemini-2.5-pro-preview-tts`). Hỗ trợ đơn giọng, đa giọng hội thoại, và style prompting.

## Yêu cầu

```bash
pip install requests
```

Cần có Gemini API key từ [Google AI Studio](https://aistudio.google.com/).

## Cài đặt

1. Clone hoặc tải file `tts.py`
2. Mở file và thay `YOUR_GEMINI_API_KEY` bằng API key của bạn:
   ```python
   API_KEY = "your-actual-key-here"
   ```

## Cách dùng

### 1. Single Speaker — Một giọng đọc

```python
from tts import single_speaker

single_speaker(
    text="Xin chào! Đây là Gemini Text to Speech.",
    voice="Aoede",
    output_file="output.wav"
)
```

Hỗ trợ **audio tags** để điều khiển cảm xúc:

```python
single_speaker(
    text="""[excitedly] Tin tức tuyệt vời!
            [whispers] Đây là bí mật nhé...
            [shouting] Chú ý!
            [tired] Ừ thôi, mệt rồi.""",
    voice="Fenrir"
)
```

### 2. Multi Speaker — Hội thoại nhiều người

```python
from tts import multi_speaker

multi_speaker(
    text="""An: Chào Bình! Hôm nay bạn thế nào?
            Bình: Mình ổn lắm, cảm ơn. Còn bạn?
            An: Mình cũng tốt! Tối nay đi ăn không?
            Bình: Đi thôi!""",
    speakers={
        "An": "Aoede",    # Giọng Breezy
        "Bình": "Charon", # Giọng Informative
    },
    output_file="output_multi.wav"
)
```

Tên nhân vật trong `text` phải khớp chính xác với key trong dict `speakers`.

### 3. Style Prompting — Phong cách tùy chỉnh

```python
from tts import styled_speech

styled_speech(
    transcript="Kính chào quý vị! Đây là bản tin thời sự lúc 7 giờ tối.",
    voice="Rasalgethi",
    style="professional news anchor, calm and authoritative",
    output_file="output_styled.wav"
)
```

## Danh sách 30 giọng đọc

| Giọng | Phong cách |
|---|---|
| Zephyr | Bright |
| Puck | Upbeat |
| Charon | Informative |
| Kore | Firm |
| Fenrir | Excitable |
| Leda | Youthful |
| Orus | Firm |
| Aoede | Breezy |
| Callirrhoe | Easy-going |
| Autonoe | Bright |
| Enceladus | Breathy |
| Iapetus | Clear |
| Umbriel | Easy-going |
| Algieba | Smooth |
| Despina | Smooth |
| Erinome | Clear |
| Algenib | Gravelly |
| Rasalgethi | Informative |
| Laomedeia | Upbeat |
| Achernar | Soft |
| Alnilam | Firm |
| Schedar | Even |
| Gacrux | Mature |
| Pulcherrima | Forward |
| Achird | Friendly |
| Zubenelgenubi | Casual |
| Vindemiatrix | Gentle |
| Sadachbia | Lively |
| Sadaltager | Knowledgeable |
| Sulafat | Warm |

## Định dạng output

File WAV: 24000 Hz, mono, 16-bit PCM.

## Chạy ví dụ có sẵn

```bash
python tts.py
```

Sẽ tạo ra 4 file WAV minh họa: `vi_du_1_single.wav`, `vi_du_2_tags.wav`, `vi_du_3_multi.wav`, `vi_du_4_styled.wav`.

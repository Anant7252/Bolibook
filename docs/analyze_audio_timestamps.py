import sys
import os
sys.path.append('d:/bolibook/backend')
from app.core.config import settings
from google import genai

client = genai.Client(api_key=settings.GEMINI_API_KEY)
audio_path = 'd:/bolibook/Generated Audio November 30, 2026 - 2_04AM.wav'

print("Uploading audio to Gemini for precise timestamp analysis...")
audio_file = client.files.upload(file=audio_path)
print("Uploaded file:", audio_file.name)

prompt = """
Analyze this audio recording of a demo script.
Provide a detailed transcription with exact timestamps [MM:SS or SS.S seconds] for each section:
1. Introduction: start and end time.
2. Spoken command 1 ("Ramesh ne 500 rupaye ka rashan liya..."): exact start and end time.
3. Explanation of split payment: exact start and end time.
4. Spoken command 2 ("2 kilo cheeni..."): exact start and end time.
5. Explanation of multi-item grocery bill: exact start and end time.
6. Spoken command 3 ("Ramesh ka hisaab dikhao..."): exact start and end time.
7. Explanation of disambiguation / Ramesh Kumar & Sahu: exact start and end time.
8. Receipt & WhatsApp explanation: exact start and end time.
9. Cost, speed, and conclusion: exact start and end time.

Please output as structured JSON or clean Markdown with exact start_second and end_second for each event.
"""

response = client.models.generate_content(
    model='gemini-3.8-flash',
    contents=[audio_file, prompt]
)

print("\n--- TIMESTAMPS REPORT ---")
print(response.text)

with open("d:/bolibook/docs/audio_timestamps.txt", "w", encoding="utf-8") as f:
    f.write(response.text)

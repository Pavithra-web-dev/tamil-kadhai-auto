"""Natural Google (Gemini) voice for an Instagram reel, run in the "IG AI clips" workflow.
  python3 ig/tts.py ig/voice-script.txt   -> ig/out/voice.wav (24 kHz mono)
The key comes from the environment and is never printed.
"""
import base64, json, os, sys, time, urllib.error, urllib.request, wave

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
os.makedirs(OUT, exist_ok=True)
KEY = os.environ.get("GEMINI_API_KEY", "").strip().lstrip("﻿")
MODELS = ["gemini-3.8-flash-tts", "gemini-3.1-flash-tts-preview", "gemini-2.5-flash-preview-tts"]
VOICES = os.environ.get("TTS_VOICES", "Leda,Aoede,Kore").split(",")
STYLE = ("Read aloud ONLY the script between <script> and </script>. Do not read these directions. "
         "Voice: a friendly young Chennai woman making an Instagram reel for small business owners, "
         "natural spoken Tamil mixed with English words, warm, confident and lively, quick pace, "
         "a little smile in the voice, a short pause after each numbered point, not robotic, not formal.\n\n<script>\n")
END = "\n</script>"


def log(line):
    print(line, flush=True)
    with open(os.path.join(OUT, "report.txt"), "a", encoding="utf-8") as f:
        f.write(line + "\n")


arg = sys.argv[1]
if os.path.isdir(arg):  # a folder of scripts: one voice each, ig/out/<script>.wav
    VOICES = os.environ.get("TTS_VOICES", "Aoede").split(",")
    jobs = [(os.path.join(arg, f), os.path.splitext(f)[0]) for f in sorted(os.listdir(arg)) if f.endswith(".txt")]
else:
    jobs = [(arg, None)]
for path, tag in jobs:
  text = open(path, encoding="utf-8").read().strip()
  for voice in VOICES:
      for model in MODELS:
          body = {"contents": [{"parts": [{"text": STYLE + text + END}]}],
                  "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {
                      "voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice.strip()}}}}}
          for attempt in range(3):
              req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                                           data=json.dumps(body).encode(),
                                           headers={"x-goog-api-key": KEY, "Content-Type": "application/json"})
              try:
                  r = json.load(urllib.request.urlopen(req, timeout=300))
                  pcm = base64.b64decode(r["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
                  name = f"{tag}.wav" if tag else f"voice-{voice.strip()}.wav"
                  with wave.open(os.path.join(OUT, name), "wb") as w:
                      w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(pcm)
                  secs = len(pcm) / 48000
                  limit = len(text.split()) * 0.75 + 6  # far longer than the words means the directions were read too
                  log(f"{name}: OK {model} {secs:.1f}s" + (f" WARNING longer than expected ({limit:.0f}s): check it did not read the directions" if secs > limit else ""))
                  break
              except urllib.error.HTTPError as e:
                  log(f"{voice} {model}: HTTP {e.code} {e.read().decode('utf-8', 'replace')[:200]}")
                  if e.code == 429 and attempt < 2:
                      time.sleep(30); continue
                  break
              except Exception as e:
                  log(f"{voice} {model}: {e}")
                  break
          if os.path.exists(os.path.join(OUT, f"{tag}.wav" if tag else f"voice-{voice.strip()}.wav")):
              break

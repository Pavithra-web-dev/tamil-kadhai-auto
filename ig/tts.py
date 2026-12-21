"""Natural Google (Gemini) voice for an Instagram reel, run in the "IG AI clips" workflow.
  python3 ig/tts.py ig/voice-script.txt   -> ig/out/voice.wav (24 kHz mono)
The key comes from the environment and is never printed.
"""
import base64, json, os, sys, time, unicodedata, urllib.error, urllib.request, wave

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
BRISK = ("Read aloud ONLY the script between <script> and </script>. Do not read these directions. "
         "Voice: a real young Chennai woman talking to a friend in an Instagram reel. Natural spoken Tamil mixed with "
         "English words, lively and confident, a smile in the voice. Speak FAST, at normal excited conversation speed, "
         "words flowing together, only a tiny breath between sentences. Never slow, never like an announcer. "
         "The whole script takes about {s:.0f} seconds.\n\n<script>\n")
MIN_RATE = 11.0   # the owner's favourite takes run at about 13; slower ones sound like a machine


def weight(text):
    """Rough speaking length (same rule as ig-auto/render.py)."""
    return sum((0.3 if unicodedata.category(c).startswith("M") else 1.7) if "\u0b80" <= c <= "\u0bff"
               else (1.0 if c.isalnum() else 0.0) for c in text)


def log(line):
    print(line, flush=True)
    with open(os.path.join(OUT, "report.txt"), "a", encoding="utf-8") as f:
        f.write(line + "\n")


arg = sys.argv[1]
if os.path.isdir(arg):  # a folder of scripts: one voice each, ig/out/<script>.wav
    VOICES = os.environ.get("TTS_VOICES", "Aoede").split(",")
    MODELS = [MODELS[1], MODELS[0], MODELS[2]]  # 3.1 keeps the brisk pace; 3.8 often reads slowly
    jobs = [(os.path.join(arg, f), os.path.splitext(f)[0]) for f in sorted(os.listdir(arg)) if f.endswith(".txt")]
else:
    jobs = [(arg, None)]
for path, tag in jobs:
  text = open(path, encoding="utf-8").read().strip()
  best = 0.0        # folder mode: up to 3 takes, keep the fastest, stop at the first brisk one
  for voice in VOICES:
      for model in MODELS:
          body = {"contents": [{"parts": [{"text": (BRISK.format(s=weight(text) / 13) if tag else STYLE) + text + END}]}],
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
                  if tag:
                      rate = weight(text) / (len(pcm) / 48000)
                      log(f"{name}: take {attempt + 1} {model} {len(pcm) / 48000:.1f}s rate {rate:.1f}")
                      if rate <= best:
                          continue
                      best = rate
                  with wave.open(os.path.join(OUT, name), "wb") as w:
                      w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(pcm)
                  secs = len(pcm) / 48000
                  limit = len(text.split()) * 0.75 + 6  # far longer than the words means the directions were read too
                  log(f"{name}: OK {model} {secs:.1f}s" + (f" WARNING longer than expected ({limit:.0f}s): check it did not read the directions" if secs > limit else ""))
                  if tag and best < MIN_RATE:
                      continue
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

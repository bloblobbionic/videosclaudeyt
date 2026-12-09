# Genera la voz de cada línea con ElevenLabs (clave inyectada por el proxy) -> vo/<id>.mp3 + vo/<id>.json
import json, sys, base64, urllib.request, os, time
VOCES = {"narrador": "nPczCjzI2devNBz1zQrb",  # Brian
         "mujer": "EXAVITQu4vr4xnSDxMaL",     # Sarah (megafonía)
         "vecina": "FGY2WhTYpPnrIDTdsKH5",    # Laura
         "joven": "N2lVS1w4EtoT3dr4eOWO",     # Callum
         "jefe": "JBFqnCBsd6RMkjVDRZzb"}      # George
def tts(text, voice, out):
    body = {"text": text, "model_id": "eleven_v3", "language_code": "es",
            "voice_settings": {"stability": 0.5, "similarity_boost": 0.8}}
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{voice}/with-timestamps?output_format=mp3_44100_128",
        data=json.dumps(body).encode(), headers={"Content-Type": "application/json", "xi-api-key": "dummy"})
    r = None
    for i in range(3):
        try:
            r = json.load(urllib.request.urlopen(req, timeout=120)); break
        except urllib.error.HTTPError as e:
            print(e.code, e.read()[:300]); 
            if e.code in (401, 402, 403, 422): sys.exit(1)
            time.sleep(3)
    if r is None: sys.exit("fallo " + out)
    open(out, "wb").write(base64.b64decode(r["audio_base64"]))
    json.dump(r.get("alignment"), open(out[:-4] + ".json", "w"), ensure_ascii=False)
ep = sys.argv[1]; quien = json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}
os.makedirs(f"{ep}/vo", exist_ok=True)
for lid, say, sub in json.load(open(f"{ep}/lines.json")):
    out = f"{ep}/vo/{lid}.mp3"
    if os.path.exists(out): continue
    tts(say, VOCES[quien.get(lid, "narrador")], out); print("ok", out, flush=True)

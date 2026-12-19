"""Build the 20 s Real Name Town project: subset story.json + Kokoro narration.

Voices:  am_michael  ("Mike")  -> narrator for the whole story
         am_adam     ("Adam")  -> the closing line "... Don't answer."

Outputs:
  <proj>/story.json              7 shots (old shots 0,5,6,7,15,16,17)
  <proj>/build/timing.json       line timings measured from the generated speech
  <proj>/audio/vo.wav            44.1 kHz mono narration placed on the timeline
  <proj>/build/voice_report.json per-line timings + alignment stats
"""
import json
import os
import re
import shutil
import sys
import wave

import numpy as np
from scipy.signal import resample_poly

SRC_PROJ = r"C:\Users\Admin\Documents\Default Project\blocky-projects\real-name-town"
PROJ = r"C:\Users\Admin\Documents\Default Project\blocky-projects\real-name-town-20s"
KOKORO_DIR = r"C:\Users\Admin\AppData\Local\Temp\opencode\kokoro"
SKILL_AUDIO = r"C:\Users\Admin\Documents\roblox skills\town-story-engine-main\audio_tools"
sys.path.insert(0, SKILL_AUDIO)
import narrate  # noqa: E402  (tidy + pocketsphinx aligner)

KEEP = [0, 5, 6, 7, 15, 16, 17]
VOICE_BY_NEW_SHOT = {0: "am_michael", 1: "am_michael", 2: "am_michael", 3: "am_michael",
                     4: "am_michael", 5: "am_michael", 6: "am_adam"}
GAP_AFTER = {0: 0.32, 1: 0.32, 2: 0.32, 3: 0.42, 4: 0.32, 5: 0.46}   # silence after each shot's last word
LEAD = 0.12
TAIL = 0.90
TARGET_TOTAL = 20.0
SR_OUT = 44100


def plain(text):
    return text.replace("*", "").strip()


def load_shot_texts(story):
    out = []
    for sh in story["shots"]:
        lines = [plain(l if isinstance(l, str) else l.get("text", "")) for l in sh["lines"]]
        out.append(lines)
    return out


def synth_shot(tts, voice, lines, speed, align):
    text = " ".join(lines)
    samples, sr = tts.create(text, voice=voice, speed=float(speed), lang="en-us")
    assert sr == narrate.SR
    a = narrate.tidy(np.asarray(samples, dtype=np.float32), sr)
    toks = [w for ln in lines for w in ln.split() if narrate.norm(w)]
    dur = len(a) / sr
    T = align(a, toks)
    # count how many aligned tokens belong to each line
    counts, idx = [], 0
    for ln in lines:
        n = sum(1 for w in ln.split() if narrate.norm(w))
        counts.append(n)
        idx += n
    T = narrate.fill(T, toks, dur)
    line_times, k = [], 0
    for n in counts:
        ws = T[k:k + n]
        line_times.append((ws[0][0], ws[-1][1]))
        k += n
    return a, line_times, T, toks, text


def layout(takes, speed):
    """takes: list per shot of (audio_24k, line_times). Returns placed lines, total, vo audio (24k)."""
    t = LEAD
    placed, audio_parts, report = [], [], []
    for si, (a, lts) in enumerate(takes):
        off = t
        for s, e in lts:
            placed.append((off + s, off + e))
        audio_parts.append((off, a))
        report.append({"shot": si, "voice": VOICE_BY_NEW_SHOT[si], "offset": round(off, 3), "dur": round(len(a) / 24000, 3),
                       "lines": [[round(off + s, 3), round(off + e, 3)] for s, e in lts]})
        t = off + lts[-1][1] + GAP_AFTER.get(si, 0.32)
    return placed, report


def main():
    os.makedirs(os.path.join(PROJ, "build"), exist_ok=True)
    os.makedirs(os.path.join(PROJ, "audio"), exist_ok=True)

    src_story = json.load(open(os.path.join(SRC_PROJ, "story.json"), encoding="utf8"))
    story = {k: v for k, v in src_story.items() if k != "shots"}
    story["shots"] = [src_story["shots"][i] for i in KEEP]
    json.dump(story, open(os.path.join(PROJ, "story.json"), "w", encoding="utf8"), indent=1)
    shot_texts = load_shot_texts(story)

    from kokoro_onnx import Kokoro
    tts = Kokoro(os.path.join(KOKORO_DIR, "kokoro-v1.0.onnx"), os.path.join(KOKORO_DIR, "voices-v1.0.bin"))
    align = narrate.aligner()

    # natural-speed pass to learn the length, then pick one shared speed
    nat = []
    for si, lines in enumerate(shot_texts):
        a, lts, T, toks, text = synth_shot(tts, VOICE_BY_NEW_SHOT[si], lines, 1.0, align)
        nat.append((si, len(a) / 24000, lts[-1][1] - lts[0][0]))
    speech_nat = sum(x[2] for x in nat)
    gaps = sum(GAP_AFTER.values()) + LEAD + TAIL
    speed = float(np.clip((speech_nat + gaps) / TARGET_TOTAL, 0.92, 1.22)) * 1.0
    # iterate: Kokoro duration scales ~ 1/speed
    for _ in range(3):
        speed = float(np.clip(speed * ((speech_nat / speed + gaps) / TARGET_TOTAL), 0.9, 1.25))
    print(f"natural speech {speech_nat:.2f}s + gaps {gaps:.2f}s -> speed {speed:.3f} for {TARGET_TOTAL}s")

    takes, full_report = [], []
    for si, lines in enumerate(shot_texts):
        a, lts, T, toks, text = synth_shot(tts, VOICE_BY_NEW_SHOT[si], lines, speed, align)
        takes.append((a, lts))
        full_report.append({"shot": si, "voice": VOICE_BY_NEW_SHOT[si], "text": text,
                            "dur": round(len(a) / 24000, 3),
                            "words": [[w, round(float(t[0]), 3), round(float(t[1]), 3)] for w, t in zip(toks, T)]})
        print(f"  shot {si} [{VOICE_BY_NEW_SHOT[si]}] {len(a)/24000:.2f}s  lines {[(round(s,2), round(e,2)) for s, e in lts]}")

    placed, report = layout(takes, speed)
    last_end = placed[-1][1]
    tail = max(0.6, TARGET_TOTAL - last_end)      # land exactly on 20.000 s (600 frames)
    total = round(last_end + tail, 3)
    audio = np.zeros(int(round(total * 24000)), dtype=np.float32)
    for (off, a), (lts) in zip([(off, a) for (off, a), (ai, li) in zip([(r["offset"], tk[0]) for r, tk in zip(report, takes)], takes)], [tk[1] for tk in takes]):
        i = int(round(off * 24000))
        n = min(len(a), len(audio) - i)
        audio[i:i + n] += a[:n]
    # gentle normalisation to -1 dBFS peak (bs.py mix applies loudnorm at the end)
    peak = float(np.abs(audio).max()) or 1.0
    audio = audio / peak * 0.89
    audio44 = resample_poly(audio, 147, 80).astype(np.float32)
    w = wave.open(os.path.join(PROJ, "audio", "vo.wav"), "wb")
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR_OUT)
    w.writeframes((np.clip(audio44, -1, 1) * 32767).astype("<i2").tobytes()); w.close()

    # timing.json in story line order
    line_objs, li = [], 0
    for si, sh in enumerate(story["shots"]):
        for l in sh["lines"]:
            s, e = placed[li]; li += 1
            line_objs.append({"text": l if isinstance(l, str) else l.get("text", ""), "start": round(s, 3), "end": round(e, 3)})
    assert li == len(placed)
    json.dump({"source": "kokoro:am_michael+am_adam", "lines": line_objs, "total": total},
              open(os.path.join(PROJ, "build", "timing.json"), "w"), indent=1)
    story["tail"] = round(tail, 3)      # last shot end = last line end + tail = 20.000 exactly
    json.dump(story, open(os.path.join(PROJ, "story.json"), "w", encoding="utf8"), indent=1)
    json.dump({"speed": round(speed, 4), "total": total, "lead": LEAD, "tail": round(tail, 3), "gaps": GAP_AFTER,
               "takes": full_report, "timeline": report},
              open(os.path.join(PROJ, "build", "voice_report.json"), "w"), indent=1)
    print(f"total {total:.3f}s -> {int(round(total*30))} frames @30fps, timing lines {len(line_objs)}")
    for i, o in enumerate(line_objs):
        print(f"  {i:2d} {o['start']:6.2f}-{o['end']:6.2f}  {o['text']}")


if __name__ == "__main__":
    main()

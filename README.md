<div align="center">

# 🎬 ROBLOX SKILLS

**The story-short factory — skills, engines, and a finished 20-second Roblox-style short.**
**Everything renders locally on your own computer. No footage. No editing app. No AI video generators.**

[![Roblox](https://img.shields.io/badge/Roblox-Short-FF3B30?style=for-the-badge&logo=roblox&logoColor=white)](https://github.com/ItsPRIMEx)
[![Three.js](https://img.shields.io/badge/Three.js-Headless%20Chrome-000000?style=for-the-badge&logo=three.js&logoColor=white)](https://threejs.org)
[![Kokoro TTS](https://img.shields.io/badge/Kokoro-TTS-7C3AED?style=for-the-badge&logo=audio&logoColor=white)](https://github.com/thewh1teagle/kokoro-onnx)
[![ffmpeg](https://img.shields.io/badge/ffmpeg-Mix%20%26%20Encode-007808?style=for-the-badge&logo=ffmpeg&logoColor=white)](https://ffmpeg.org)
[![Stars](https://img.shields.io/github/stars/ItsPRIMEx/roblox-skills?style=for-the-badge&logo=github&color=FFD700)](https://github.com/ItsPRIMEx/roblox-skills/stargazers)

<img src="real-name-town/preview.gif" width="300" alt="Real Name Town preview" />

### ▶️ [WATCH THE FULL 20s SHORT](real-name-town/real_name_town_20s.mp4)

</div>

---

## 🔥 Featured build — **Real Name Town**

> *In this town, never tell anyone your real name.*

A new kid moves into a town where everybody hides behind nicknames — the mayor is **He-Who-Smiles**, the doctor is **Tuesday**. On his first day a girl asks his name. He thinks, *"What's the harm?"* By morning, she answers to it. Then last week, another new kid walks in… **“… Don’t answer.”**

| | |
|---|---|
| **Runtime** | 20.000 s · 600 frames |
| **Format** | 720×1280 vertical · 30 fps · H.264 + AAC 192k stereo |
| **Loudness** | −13.7 LUFS · peak −0.8 dBFS |
| **Narrator** | **Mike** (`am_michael`, Kokoro) |
| **Closing line** | **Adam** (`am_adam`, Kokoro) — *“… Don’t answer.”* |
| **Music** | Original 20 s bed — 120 bpm, A minor, celesta + plucks + bass + shaker, ducked under speech |
| **Voice sync** | Per-line forced alignment (pocketsphinx) → captions & SFX anchored to words |
| **Size** | 9.5 MB |

**Source files:** [`real-name-town/real-name-town-20s/`](real-name-town/real-name-town-20s)
`story.json` · `make_voice.py` · `make_music.py` · `audio/vo.wav` · `audio/music.mp3` · `build/timing.json`

```bash
# Rebuild from scratch
python make_voice.py                 # Kokoro narration + word timings
python make_music.py                 # original music bed → audio/music.mp3
node render.mjs check .              # validate story → build/info.json + events.json
node render.mjs preview .            # contact sheet
node render.mjs frames . --workers 4 # 600 frames through headless Chrome
python bs.py mix . --music-db -15    # VO + SFX + ducked music → build/mix.wav
python bs.py encode . --out out/real_name_town_20s.mp4
```

---

## 📦 What's inside

| Folder | What it is |
|---|---|
| 🎬 **`Roblox Animation/blocky-3d-story-video`** | Claude skill bundle (`.skill`) for blocky toy-avatar story shorts — titles → script → voice → cast → storyboard → render → QA, scored against measured targets. |
| ⚡ **`Roblox-shorts (1) (1)/blocky-shorts`** | The pipeline used for the 20 s cut: Three.js scene engine, headless-Chrome frame renderer (`render.mjs`), audio/SFX mixer (`bs.py`), SFX synth, ElevenLabs helper, story-formula & QA references. |
| 🏘️ **`town-story-engine-main`** | Full **“In this town…”** story engine: 33 blocky characters, bouncy 3D animation, audio tools (`narrate.py`, `mix.py`, Kokoro/edge TTS), Blender/bounce tooling, `make_video.py`. |
| 🧠 **`roblox-in-this-town-main`** | Roblox Studio MCP skill: how viral Roblox story shorts are built — places, faces, acting, camera, effects, voice, captions, quality checks, pitfalls. |
| 🎨 **`claude-animation-skills-main`** | Claude Code animation skill pack with 15 render styles: `/ps2`, `/sims`, `/roblox`, `/anthropic`, `/vox`, `/low-poly`, `/minecraft`, `/zach-3d-films`, `/kurzgesagt`, `/dan-koe`, `/stick-figure`, `/map-route`, `/breakdown`, `/graph`, `/minimalistic-graphics`. |
| 📄 **`ROBLOX SKILL FILE -20261218T164602Z-1-001`** | Word guides — the *“In This Town”* Claude skill file + how to create with Roblox Studio. |
| 🎞️ **`real-name-town`** | The finished 20 s short (`real_name_town_20s.mp4`), poster, preview GIF, and the project source that built it. |
| 📚 **`references`** | 13 viral Roblox story Shorts saved locally (1080p MP4, ~57.5M combined views) + [index and study notes](references/README.md). |

> Some folders contain their original extracted `name/name/` nesting (for example `claude-animation-skills-main/claude-animation-skills-main/` and `town-story-engine-main/town-story-engine-main/`).

---

## 📚 Reference shelf — `references/`

13 viral Roblox story Shorts saved for study — **~57.5M collective views**, 1080p MP4, full index and hook notes in **[`references/README.md`](references/README.md)**.

| Creator | Short | Views |
|---|---|---:|
| Dylan Rants | The Sea Monster 🌊 | 19.5M |
| SensBlox | Zombies Chase Sounds 🧟 | 9.6M |
| butter blox | The Hours ⌛ | 9.2M |
| Borky | In My City You CAN'T Goon | 5.1M |
| Kalemod | The Smoke Alarm Who Cried Wolf 🚨 | 4.7M |
| Veezex | Black Power 👁️ | 4.6M |
| Blokaisen | He Only Said "Salmon" 🍙 | 2.3M |
| + 6 more | Thorfinn edits, HUSS HERO ×2, deejRants, Averix, LoFeRCrafts | — |

---

## 🛠️ The stack

- **Renderer** — Three.js in headless Chrome (SwiftShader WebGL), frames screenshotted over the DevTools protocol.
- **Voice** — local [Kokoro](https://github.com/thewh1teagle/kokoro-onnx) ONNX voices (`am_michael`, `am_adam`, …) + pocketsphinx word alignment.
- **Music & mix** — procedural synthesis (numpy/scipy) → `mix.wav` with sidechain ducking → `loudnorm` at −14 LUFS, true peak −1 dB.
- **Encode** — `ffmpeg`: `libx264 -preset medium -crf 18 -pix_fmt yuv420p -movflags +faststart` + AAC 192k, `-shortest`.

---

## 🗺️ Repo map

```text
roblox-skills/
├── README.md
├── references/                      13 viral Roblox Shorts + study guide
│   ├── README.md
│   └── 01-…13-*.mp4
├── real-name-town/
│   ├── real_name_town_20s.mp4      ⬅ the 20 s short
│   ├── poster.jpg / preview.gif
│   └── real-name-town-20s/         story + voices + music + timing + scripts
├── Roblox Animation/
│   └── blocky-3d-story-video/      skill bundle
├── Roblox-shorts (1) (1)/
│   └── blocky-shorts/              engine + renderer + mixer
├── town-story-engine-main/         “In this town…” engine
├── roblox-in-this-town-main/       Roblox Studio short-form skill
├── claude-animation-skills-main/   15-style animation kit
└── ROBLOX SKILL FILE -.../         Word guides
```

---

## 📝 Notes

- Everything here renders locally — Python 3.11+, Node 20+, ffmpeg, Chrome, and the Python packages listed in the individual projects.
- Third-party skills and engines keep their own licenses (see each folder’s `LICENSE` / `README`). This repo collects them together with the original build for **Real Name Town**.
- The demo video, narration, and music bed were produced in this repo’s pipeline — feel free to fork, remix, and ship your own town.

<div align="center">

### ⭐ If this helped you, drop a star — it makes the next build faster.

**[⬆ back to the 20 s short](real-name-town/real_name_town_20s.mp4)**

</div>

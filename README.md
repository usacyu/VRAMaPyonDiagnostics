<div align="center">

# 🔍 VRAMaPyon Diagnostics

**Which models fit? And why is this one slow? — one-shot answers.**

A cute, one-shot benchmark for your local **Ollama** models on Windows: see every model's *fit* at a glance (✅ fits / ⚠️ tight / 🔴 won't fit), then run a real inference to measure speed and spot the bottleneck.

<img src="https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white" alt="Python">
<img src="https://img.shields.io/badge/GUI-CustomTkinter-9b6bd6" alt="CustomTkinter">
<img src="https://img.shields.io/badge/OS-Windows-0078D6?logo=windows&logoColor=white" alt="Windows">
<img src="https://img.shields.io/badge/LLM-Ollama-000000?logo=ollama&logoColor=white" alt="Ollama">
<img src="https://img.shields.io/badge/GPU-NVIDIA-76B900?logo=nvidia&logoColor=white" alt="NVIDIA">
<img src="https://img.shields.io/badge/License-see%20Terms-lightgrey" alt="License">
<img src="https://img.shields.io/badge/made%20with-%F0%9F%90%BE-EA4C9D" alt="made with paw">

[日本語](README_JA.md) ｜ **English**

</div>

---

## ✨ What is this?

Running local LLMs, you keep asking two things: *"will this model even fit in my VRAM?"* and *"why does it feel slow?"*

**VRAMaPyon Diagnostics** answers both:

- 📋 **A list, not a dropdown.** Every model you have, sorted small → large, each tagged ✅ **fits** / ⚠️ **tight** / 🔴 **won't fit** — so the boundary of "what your card can take" is visible in one glance.
- 🔍 **A real benchmark.** Pick one and it actually runs inference, measuring time-to-first-token, tokens/sec, and average GPU utilization — then gives you a friendly verdict on where the bottleneck is.

It's the companion to **[VRAMaPyon](https://github.com/usacyu/VRAMaPyon)** 🐾. That one is *passive live monitoring* (who's eating VRAM, free it); this one is an *active one-shot diagnosis* (is this model fast? why not?). Kept as separate tools on purpose — VRAMaPyon launches this from its 🔍 **Diagnose** button.

<div align="center">
<img src="完成_モデル一覧.png" width="420" alt="Model list with fit badges">
</div>

## 🖥 Screen

The GPU card up top (VRAM used / free, load, temp), then every model as a card with its fit badge and the VRAM it needs. The fit check is smart: it assumes the model you *currently* have loaded will swap out, so the "room for a new model" includes the VRAM that one would free.

Pick a model, hit **🔍 Diagnose**, and the same screen flips to the results. The whole UI speaks Japanese and English (🌐 button).

<div align="center">
<img src="完成_診断結果.png" width="420" alt="Diagnosis result">
&nbsp;&nbsp;
<img src="完成_英語版.png" width="420" alt="English UI">
</div>

## 🌟 Features

| Feature | Description |
|---|---|
| 📋 Fit at a glance | Every model in a list (small→large) tagged ✅ fits / ⚠️ tight / 🔴 won't fit, with size + needed VRAM |
| 🧠 Smart fit logic | Judged against *effective free* VRAM = current free **+** the VRAM the loaded model would free when swapped out |
| 🔄 Re-check | Refresh free VRAM after releasing something, to see if a model now fits |
| 🔍 Real benchmark | Runs an actual inference: time-to-first-token, generation time, tokens/sec, tokens generated |
| 🎮 GPU utilization | Samples GPU load *during* inference, so a low number flags a CPU/RAM bottleneck |
| 💭 Thinking ON/OFF | For thinking models (qwen3 / qwq / deepseek-r1·r2 / marco-o1) it compares `/think` vs `/no_think` and tells you if thinking is worth the wait |
| 📋 Overall verdict | A friendly ✅/⚠️/🔴 summary: VRAM headroom, how much of the model is on the GPU, speed, GPU usage, thinking overhead |
| 🌐 JP / EN | The whole UI switches language on the fly |
| 🎀 Pop & cute | Same friendly design as VRAMaPyon |

## 💻 Requirements

| Item | Details |
|---|---|
| OS | Windows 10 / 11 |
| Python | 3.10+ |
| LLM | [Ollama](https://ollama.com/) running locally (default `http://localhost:11434`) with at least one model pulled |
| GPU | An NVIDIA GPU for the GPU card & utilization (`nvidia-smi`). The model list still works without it |
| Libraries | `customtkinter` (auto-installed on first run) — nothing else; Ollama is reached with stdlib `urllib` |

## 🚀 Setup

```bash
# Start it
python VRAMaPyonDiagnostics.py
```

On first launch it installs `customtkinter` automatically if it's missing.

> 💡 Already using **[VRAMaPyon](https://github.com/usacyu/VRAMaPyon)**? Just press its 🔍 **Diagnose** button — it finds and launches this tool for you.

## 🔍 How the diagnosis works

1. **Pick a model** from the list (the badge already told you if it fits).
2. It runs one real inference with a short prompt and streams the response, timing everything.
3. For thinking models it runs twice — once with thinking ON, once OFF — and compares the totals.
4. You get cards for **VRAM fit**, **speed**, (optionally) **thinking compare**, and an **overall** read with concrete suggestions.

Some things it flags:

- 🔴 **Slow generation (< 5 t/s)** → the GPU may not be doing the work.
- 🔴 **Low GPU load during inference** → CPU/RAM is likely the bottleneck (model spilled out of VRAM).
- ⚠️ **Part of the model spilled to RAM** → it'll be slower; free some VRAM and re-check.
- 💡 **Thinking adds a lot of time** → consider `/no_think` in OpenWebUI or turning thinking off in the model settings.

## 🔧 Troubleshooting

| Symptom | Check |
|---|---|
| "Can't reach Ollama" | Start Ollama, then press 🔄 |
| No models listed | Pull a model first (e.g. `ollama pull llama3.2`) |
| GPU card says it can't read info | `nvidia-smi` isn't available (non-NVIDIA GPU). The model list still works |
| A model shows ⚠️ tight | It fits on the card but you'll need to free other apps' VRAM first |

## 🙏 Acknowledgments

- [Ollama](https://ollama.com/) — the local LLM runtime this tool talks to
- [CustomTkinter](https://customtkinter.tomschimansky.com/) — GUI framework
- [NVIDIA System Management Interface](https://developer.nvidia.com/system-management-interface) — GPU info & utilization
- [VRAMaPyon](https://github.com/usacyu/VRAMaPyon) — its live-monitoring sibling 🐾

## 📜 Terms of Use & Disclaimer

- The copyright of this software belongs to the author (All rights reserved).
- Personal use and tinkering on your own machine are welcome. **Please do not redistribute it or publish modified versions without permission** (if you'd like to, just ask!).
- Use at your own risk. The author assumes no responsibility for any damages arising from its use.

---

<div align="center">

🔍 **VRAMaPyon Diagnostics** — see what fits, find out why it's slow.

</div>

# ============================================================
#  VRAMaぴょん診断 🔍 by くろぴな （GUI版）
#  ・全モデルを一覧で「乗る？ギリギリ？乗らない？」が一目でわかる
#  ・選んで診断 → 速度/思考ON-OFF/総合診断を可愛く表示
#  ・VRAMaぴょん（VRAMaPyon）と同じポップ＆キュート デザインで統一
#  ・推論はワーカースレッドで走らせる（UIは固まらない）
#  ・🌐 日英トグル対応（LANG＋TR＋t()）
#
#  VRAMaぴょん（ライブVRAM監視）の🔍「詳しく診断」から起動する相棒ツール。
#  あっちは“受け身のライブ監視”、こっちは“能動的なワンショット診断”。
# ============================================================

import os
import sys
import json
import time
import threading
import subprocess
import urllib.request

try:
    import customtkinter as ctk
except ImportError:
    print("【準備】customtkinter をインストールするね...")
    subprocess.run([sys.executable, "-m", "pip", "install", "customtkinter"], check=True)
    import customtkinter as ctk

# ─────────────────────────────────────────────────────────
#  設定
# ─────────────────────────────────────────────────────────
OLLAMA_URL  = "http://localhost:11434"
NOWIN       = 0x08000000 if os.name == "nt" else 0
OVERHEAD_GB = 1.5                       # モデル以外に要る推定オーバーヘッド
THINKING_MODELS = ["qwen3", "qwq", "deepseek-r1", "deepseek-r2", "marco-o1"]

# ポップ＆キュート（VRAMaPyon と同じトークン）
PINK      = "#EA4C9D"
PINK_DARK = "#D43A87"
PINK_SOFT = "#FBE3F1"
LAVENDER  = "#8B7EE8"
BG        = "#FFF4FA"
CARD      = "#FFFFFF"
INK       = "#4A3340"
SUB       = "#9B8090"
C_OK   = "#5FBF7A"
C_WARN = "#F2C744"
C_HIGH = "#F2843C"
C_CRIT = "#E8453C"
ROW_BASE = "#FBF7FF"     # 行カードの地色
ROW_LINE = "#EFE7F6"     # 未選択の枠

APP_FONT = ("Yu Gothic UI", 13)
APP_BOLD = ("Yu Gothic UI", 13, "bold")
BIG_FONT = ("Yu Gothic UI", 22, "bold")
SM_FONT  = ("Yu Gothic UI", 11)

# ─────────────────────────────────────────────────────────
#  言語 / Language（既定=日本語、🌐ボタンで日英トグル）
# ─────────────────────────────────────────────────────────
LANG = "ja"

TR = {
    "ja": {
        "app_title": "VRAMaぴょん診断 🔍 by くろぴな",
        "app_name": "VRAMaぴょん診断",
        "header_title": "VRAMaぴょん診断  🔍",
        "header_sub": "どれが乗る？選んで速さも診断するよ",
        "lang_btn": "🌐 EN",
        # 操作バー
        "btn_start": "🔍 診断スタート",
        "btn_start_running": "診断中…",
        "btn_refresh": "🔄 更新",
        "sel_prompt": "下のリストからモデルを選んでね",
        "sel_current": "選択中: {name}",
        "status_loading": "読み込み中…",
        "status_diagnosing": "🐾 「{model}」を診断中…推論を走らせてるよ（数十秒かかるかも）",
        "status_done": "診断おわり！🎉",
        # GPUカード
        "gpu_loading": "GPU情報を取得中…",
        "gpu_na": "⚠ GPU情報が取れないよ（nvidia-smi無し？）",
        "gpu_gauge_empty": "-- / -- GB",
        "gpu_name_fmt": "🎮 {name}",
        "gpu_gauge_fmt": "{used:.1f} / {total:.1f} GB  ({pct:.0f}%)",
        "gpu_sub_fmt": "空き {free:.1f} GB ・ GPU使用率 {util}% ・ 温度 {temp}°C",
        # モデル一覧
        "q_pick": "① どのモデルを診断する？",
        "fit_note": "新しく乗せられる枠 ≒ {eff:.1f} GB",
        "fit_note_detail": "（空き {free:.1f} ＋ 今のモデルが退く {loaded:.1f}）",
        "fit_note_tail": " ・ 判定はモデル入れ替え前提",
        "ollama_down": "Ollamaに繋がらないよ。起動してから🔄を押してね。",
        "no_models": "モデルが1個も無いよ。Ollamaに追加してね。",
        "row_sub": "サイズ {gb:.1f}GB ・ 必要 約{need:.1f}GB",
        "row_sub_think": " ・ 💭思考モデル（ON/OFF比較）",
        "testing": "テスト中…結果を待っててね⏳",
        # 判定バッジ
        "verdict_nogpu": "？ GPU情報なし",
        "verdict_ok": "✅ 余裕",
        "verdict_warn": "⚠️ 要整理",
        "verdict_crit": "🔴 乗らない",
        # 結果ラベル（思考ON/OFF/通常）
        "label_think_on": "思考ON",
        "label_think_off": "思考OFF",
        "label_normal": "通常",
        # 結果ビュー
        "btn_back": "← モデル一覧へ戻る",
        "result_head": "② 診断けっか: {model}",
        "err_card_title": "⚠ 推論でエラー",
        "vram_card_title": "🧠 VRAM乗り具合",
        "vram_onload": "GPUに乗ってる: {gb:.2f} GB",
        "vram_total": "モデル総サイズ: {gb:.2f} GB",
        "vram_ratio": "GPU活用率: {ratio:.0f}%",
        "speed_card_title": "⏱ 速度（{label}）",
        "r_think_time": "🧠 思考にかかった時間: {s:.2f} 秒",
        "r_ttft": "⏱ 最初の文字まで: {s:.2f} 秒",
        "r_gen": "📝 文章生成時間: {s:.2f} 秒",
        "r_total": "🕐 合計時間: {s:.2f} 秒",
        "r_tokens": "🔢 生成トークン: {n} 個",
        "r_tps": "🚀 生成速度: {tps:.1f} tokens/秒",
        "r_util": "🎮 GPU平均使用率: {u:.0f}%",
        # 思考モード比較
        "think_card_title": "💭 思考モード比較",
        "think_on_total": "思考ON 合計 : {s:.2f} 秒",
        "think_off_total": "思考OFF 合計: {s:.2f} 秒",
        "think_diff_crit": "🔴 思考ONで +{d:.1f}秒も遅い！OFF推奨",
        "think_diff_warn": "⚠️ 思考ONで +{d:.1f}秒。用途次第でOFFも",
        "think_diff_ok": "✅ 思考ON/OFFの差は {d:.1f}秒。気にしなくてOK",
        # 総合診断
        "overall_title": "📋 総合診断",
        "overall_noproblem": "🎉 大きな問題は見つからなかったよ！",
        # diagnose() の各所見
        "diag_vram_crit": "🔴 VRAMの空きがほぼない。他のアプリを閉じてみて。",
        "diag_vram_ok": "✅ VRAM空き {gb:.1f}GB で余裕あり。",
        "diag_fit_ok": "✅ モデルの {ratio:.0f}% がGPUに乗ってる。",
        "diag_fit_warn": "⚠️ モデルの {p:.0f}% がRAMにはみ出てる（遅くなる）。",
        "diag_fit_crit": "🔴 ほとんどRAMで動いてる（GPUは {ratio:.0f}% だけ）。VRAM不足。",
        "diag_tps_crit": "🔴 生成速度が遅い（5t/s未満）→ GPUが使えてないかも。",
        "diag_tps_warn": "⚠️ 生成速度がやや遅め。もう少し出せるかも。",
        "diag_tps_ok": "✅ 生成速度 {tps:.1f} t/s は良好！",
        "diag_util_crit": "🔴 推論中のGPU使用率が低い → CPU/RAMがボトルネックかも。",
        "diag_util_ok": "✅ GPU使用率 平均{u:.0f}% でちゃんと働いてる。",
        "diag_think_tip": "💡 思考ONで +{d:.1f}秒。OpenWebUIで /no_think かモデル設定で思考OFFがおすすめ。",
        # 推論テスト用プロンプト
        "test_prompt": "こんばんは",
    },
    "en": {
        "app_title": "VRAMaPyon Diagnostics 🔍 by Kuropina",
        "app_name": "VRAMaPyon Diagnostics",
        "header_title": "VRAMaPyon Diagnostics  🔍",
        "header_sub": "Which models fit? Pick one and benchmark its speed.",
        "lang_btn": "🌐 日本語",
        "btn_start": "🔍 Diagnose",
        "btn_start_running": "Diagnosing…",
        "btn_refresh": "🔄 Refresh",
        "sel_prompt": "Pick a model from the list below",
        "sel_current": "Selected: {name}",
        "status_loading": "Loading…",
        "status_diagnosing": "🐾 Diagnosing “{model}”… running inference (may take tens of seconds)",
        "status_done": "Diagnosis complete! 🎉",
        "gpu_loading": "Reading GPU info…",
        "gpu_na": "⚠ Can't read GPU info (no nvidia-smi?)",
        "gpu_gauge_empty": "-- / -- GB",
        "gpu_name_fmt": "🎮 {name}",
        "gpu_gauge_fmt": "{used:.1f} / {total:.1f} GB  ({pct:.0f}%)",
        "gpu_sub_fmt": "Free {free:.1f} GB ・ GPU load {util}% ・ Temp {temp}°C",
        "q_pick": "① Which model to diagnose?",
        "fit_note": "Room for a new model ≒ {eff:.1f} GB",
        "fit_note_detail": "(free {free:.1f} + current model frees {loaded:.1f})",
        "fit_note_tail": " ・ assumes the current model is swapped out",
        "ollama_down": "Can't reach Ollama. Start it, then hit 🔄.",
        "no_models": "No models found. Add some to Ollama.",
        "row_sub": "Size {gb:.1f}GB ・ needs ~{need:.1f}GB",
        "row_sub_think": " ・ 💭thinking model (ON/OFF compare)",
        "testing": "Testing… hang tight ⏳",
        "verdict_nogpu": "？ No GPU info",
        "verdict_ok": "✅ Fits",
        "verdict_warn": "⚠️ Tight",
        "verdict_crit": "🔴 Won't fit",
        "label_think_on": "Think ON",
        "label_think_off": "Think OFF",
        "label_normal": "Normal",
        "btn_back": "← Back to model list",
        "result_head": "② Results: {model}",
        "err_card_title": "⚠ Inference error",
        "vram_card_title": "🧠 VRAM fit",
        "vram_onload": "On GPU: {gb:.2f} GB",
        "vram_total": "Model size: {gb:.2f} GB",
        "vram_ratio": "On GPU: {ratio:.0f}%",
        "speed_card_title": "⏱ Speed ({label})",
        "r_think_time": "🧠 Thinking time: {s:.2f}s",
        "r_ttft": "⏱ Time to first token: {s:.2f}s",
        "r_gen": "📝 Generation time: {s:.2f}s",
        "r_total": "🕐 Total time: {s:.2f}s",
        "r_tokens": "🔢 Tokens generated: {n}",
        "r_tps": "🚀 Speed: {tps:.1f} tokens/s",
        "r_util": "🎮 Avg GPU load: {u:.0f}%",
        "think_card_title": "💭 Thinking mode compare",
        "think_on_total": "Think ON total : {s:.2f}s",
        "think_off_total": "Think OFF total: {s:.2f}s",
        "think_diff_crit": "🔴 Think ON is +{d:.1f}s slower! OFF recommended",
        "think_diff_warn": "⚠️ Think ON +{d:.1f}s. Consider OFF depending on use",
        "think_diff_ok": "✅ Only {d:.1f}s difference. No worries",
        "overall_title": "📋 Overall",
        "overall_noproblem": "🎉 No major problems found!",
        "diag_vram_crit": "🔴 Almost no free VRAM. Try closing other apps.",
        "diag_vram_ok": "✅ {gb:.1f}GB VRAM free — plenty of room.",
        "diag_fit_ok": "✅ {ratio:.0f}% of the model is on the GPU.",
        "diag_fit_warn": "⚠️ {p:.0f}% of the model spilled to RAM (slower).",
        "diag_fit_crit": "🔴 Mostly running on RAM (only {ratio:.0f}% on GPU). Low VRAM.",
        "diag_tps_crit": "🔴 Slow generation (<5 t/s) → the GPU may not be in use.",
        "diag_tps_warn": "⚠️ Generation is a bit slow. Could be faster.",
        "diag_tps_ok": "✅ {tps:.1f} t/s — good speed!",
        "diag_util_crit": "🔴 Low GPU load during inference → CPU/RAM may be the bottleneck.",
        "diag_util_ok": "✅ Avg GPU load {u:.0f}% — working properly.",
        "diag_think_tip": "💡 Think ON adds +{d:.1f}s. Use /no_think in OpenWebUI or turn thinking OFF in model settings.",
        "test_prompt": "Good evening",
    },
}


def t(key, **kw):
    s = TR.get(LANG, TR["ja"]).get(key) or TR["ja"].get(key, key)
    return s.format(**kw) if kw else s


# ─────────────────────────────────────────────────────────
#  データ取得（Ollamaはstdlibのurllibで完結＝依存はGUIだけ）
# ─────────────────────────────────────────────────────────
def is_thinking_model(name: str) -> bool:
    n = (name or "").lower()
    return any(k in n for k in THINKING_MODELS)


def _get_json(url, timeout=5):
    with urllib.request.urlopen(url, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def get_gpu_info() -> dict:
    try:
        r = subprocess.run(
            ["nvidia-smi",
             "--query-gpu=name,memory.total,memory.used,memory.free,utilization.gpu,temperature.gpu",
             "--format=csv,noheader,nounits"],
            capture_output=True, text=True, timeout=5, creationflags=NOWIN)
        if r.returncode != 0:
            return {}
        p = [x.strip() for x in r.stdout.strip().split(",")]
        return dict(name=p[0], total=int(p[1]), used=int(p[2]),
                    free=int(p[3]), util=int(p[4]), temp=int(p[5]))
    except Exception:
        return {}


def get_models():
    """モデル一覧。None=Ollamaに繋がらない。"""
    try:
        return _get_json(f"{OLLAMA_URL}/api/tags").get("models", [])
    except Exception:
        return None


def ollama_ps_one(name):
    try:
        for m in _get_json(f"{OLLAMA_URL}/api/ps").get("models", []):
            if m.get("name") == name:
                return m
    except Exception:
        pass
    return None


def ollama_loaded_vram_gb():
    """今ロード中のOllamaモデルが使ってるVRAM合計(GB)。別モデルを選ぶと退く分。"""
    try:
        ms = _get_json(f"{OLLAMA_URL}/api/ps").get("models", [])
        return sum(m.get("size_vram", 0) for m in ms) / 1024**3
    except Exception:
        return 0.0


def _gpu_util_monitor(stop_event, out):
    samples = []
    while not stop_event.is_set():
        try:
            r = subprocess.run(
                ["nvidia-smi", "--query-gpu=utilization.gpu",
                 "--format=csv,noheader,nounits"],
                capture_output=True, text=True, timeout=2, creationflags=NOWIN)
            if r.returncode == 0:
                samples.append(int(r.stdout.strip().split("\n")[0]))
        except Exception:
            pass
        time.sleep(0.5)
    out["util"] = samples


def run_inference(model: str, think) -> dict:
    """think=True→思考ON / False→OFF(/no_think) / None→指定なし。推論を1回走らせて計測。"""
    actual = t("test_prompt")
    options = {"num_predict": 300}
    if think is True:
        actual += " /think"
        options["think"] = True
    elif think is False:
        actual += " /no_think"
        options["think"] = False

    body = json.dumps({"model": model, "prompt": actual,
                       "stream": True, "options": options}).encode("utf-8")
    req = urllib.request.Request(f"{OLLAMA_URL}/api/generate", data=body,
                                 headers={"Content-Type": "application/json"})

    stop = threading.Event()
    mon = {}
    th = threading.Thread(target=_gpu_util_monitor, args=(stop, mon), daemon=True)
    th.start()

    first = None
    tokens = 0
    full = ""
    eval_count = eval_dur = think_dur = 0
    start = time.time()
    err = None
    try:
        with urllib.request.urlopen(req, timeout=300) as resp:
            for raw in resp:
                if not raw.strip():
                    continue
                d = json.loads(raw)
                tok = d.get("response", "")
                if tok:
                    if first is None:
                        first = time.time()
                    full += tok
                    tokens += 1
                if d.get("done"):
                    eval_count = d.get("eval_count", 0)
                    eval_dur = d.get("eval_duration", 0)
                    think_dur = d.get("think_duration", 0)
                    break
        end = time.time()
    except Exception as e:
        end = time.time()
        err = str(e)
    finally:
        stop.set()
        th.join()

    util = mon.get("util", [])
    return dict(
        total=end - start,
        ttft=(first - start) if first else None,
        gen=(end - first) if first else None,
        tps=(eval_count / (eval_dur / 1e9)) if eval_dur > 0 else None,
        think=(think_dur / 1e9) if think_dur > 0 else None,
        tokens=tokens,
        avg_util=(sum(util) / len(util)) if util else None,
        text=full, err=err)


def diagnose(gpu, model, results, ps):
    """results=[(key, infodict), ...]。(ok一覧, 注意一覧) を返す。key は think_on/think_off/normal の安定キー。"""
    ok, bad = [], []
    if gpu:
        if gpu["free"] < 512:
            bad.append(t("diag_vram_crit"))
        else:
            ok.append(t("diag_vram_ok", gb=gpu["free"] / 1024))
    if ps:
        sv, st = ps.get("size_vram", 0), ps.get("size", 0)
        if st > 0:
            ratio = sv / st * 100
            if ratio > 90:
                ok.append(t("diag_fit_ok", ratio=ratio))
            elif ratio > 50:
                bad.append(t("diag_fit_warn", p=100 - ratio))
            else:
                bad.append(t("diag_fit_crit", ratio=ratio))
    if results:
        best = min(results, key=lambda r: r[1]["total"])[1]
        if best["tps"]:
            if best["tps"] < 5:
                bad.append(t("diag_tps_crit"))
            elif best["tps"] < 15:
                bad.append(t("diag_tps_warn"))
            else:
                ok.append(t("diag_tps_ok", tps=best["tps"]))
        if best["avg_util"] is not None:
            if best["avg_util"] < 20:
                bad.append(t("diag_util_crit"))
            else:
                ok.append(t("diag_util_ok", u=best["avg_util"]))
    if is_thinking_model(model) and len(results) >= 2:
        d = dict(results)
        r_on, r_off = d.get("think_on"), d.get("think_off")
        if r_on and r_off:
            diff = r_on["total"] - r_off["total"]
            if diff > 10:
                bad.append(t("diag_think_tip", d=diff))
    return ok, bad


# ─────────────────────────────────────────────────────────
#  GUI
# ─────────────────────────────────────────────────────────
class DiagApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title(t("app_title"))
        self.geometry("640x820")
        self.minsize(560, 660)
        self.configure(fg_color=BG)
        ctk.set_appearance_mode("light")
        _ico = os.path.join(os.path.dirname(os.path.abspath(__file__)), "vramapyon_diag.ico")
        if os.path.isfile(_ico):
            self.iconbitmap(_ico)
            self.after(200, lambda: self.iconbitmap(_ico))

        self._running = False
        self._gpu = {}
        self._models = []
        self._selected = None      # 選択中モデル dict
        self._rows = {}            # モデル名 → 行フレーム（ハイライト用）
        self._loaded_gb = 0.0      # 今ロード中のOllamaモデルVRAM（別モデルを選ぶと退く）

        self._build_header()
        self._build_gpu()
        self._build_actionbar()
        self._build_body()

        self.after(150, self._reload)

    # ---- ヘッダー ----
    def _build_header(self):
        head = ctk.CTkFrame(self, fg_color=PINK, corner_radius=0, height=70)
        head.pack(fill="x")
        head.pack_propagate(False)
        ctk.CTkLabel(head, text=t("header_title"), font=("Yu Gothic UI", 24, "bold"),
                     text_color="white").pack(side="left", padx=20)
        ctk.CTkButton(head, text=t("lang_btn"), width=84, font=SM_FONT,
                      fg_color=PINK_DARK, hover_color="#B62F73", text_color="white",
                      corner_radius=14, command=self.toggle_language).pack(side="right", padx=20)
        ctk.CTkLabel(head, text=t("header_sub"),
                     font=SM_FONT, text_color=PINK_SOFT).pack(side="right", padx=4)

    # ---- GPU情報カード ----
    def _build_gpu(self):
        card = ctk.CTkFrame(self, fg_color=CARD, corner_radius=18)
        card.pack(fill="x", padx=16, pady=(12, 6))
        self.gpu_name = ctk.CTkLabel(card, text=t("gpu_loading"), font=SM_FONT, text_color=SUB)
        self.gpu_name.pack(anchor="w", padx=18, pady=(10, 0))
        self.gpu_gauge = ctk.CTkLabel(card, text=t("gpu_gauge_empty"), font=BIG_FONT, text_color=INK)
        self.gpu_gauge.pack(anchor="w", padx=18)
        self.gpu_bar = ctk.CTkProgressBar(card, height=14, corner_radius=8,
                                          progress_color=C_OK, fg_color=PINK_SOFT)
        self.gpu_bar.set(0)
        self.gpu_bar.pack(fill="x", padx=18, pady=(6, 4))
        self.gpu_sub = ctk.CTkLabel(card, text="", font=SM_FONT, text_color=SUB)
        self.gpu_sub.pack(anchor="w", padx=18, pady=(0, 10))

    # ---- 操作バー（選択中＋更新＋診断スタート＋進捗）----
    def _build_actionbar(self):
        bar = ctk.CTkFrame(self, fg_color=CARD, corner_radius=18)
        bar.pack(fill="x", padx=16, pady=6)
        top = ctk.CTkFrame(bar, fg_color="transparent")
        top.pack(fill="x", padx=16, pady=(10, 2))
        self.sel_lbl = ctk.CTkLabel(top, text=t("sel_prompt"),
                                    font=APP_BOLD, text_color=INK, anchor="w")
        self.sel_lbl.pack(side="left", fill="x", expand=True)
        self.start_btn = ctk.CTkButton(top, text=t("btn_start"), width=130, font=APP_BOLD,
                                       fg_color=PINK, hover_color=PINK_DARK, text_color="white",
                                       corner_radius=14, state="disabled", command=self._start)
        self.start_btn.pack(side="right")
        self.refresh_btn = ctk.CTkButton(top, text=t("btn_refresh"), width=84, font=APP_BOLD,
                                         fg_color=LAVENDER, hover_color="#9B7BE0",
                                         text_color="white", corner_radius=14,
                                         command=self._reload)
        self.refresh_btn.pack(side="right", padx=(0, 8))
        self.status_lbl = ctk.CTkLabel(bar, text="", font=SM_FONT, text_color="#5B3CA8",
                                       anchor="w")
        self.status_lbl.pack(fill="x", padx=16, pady=(0, 4))
        self.prog = ctk.CTkProgressBar(bar, height=10, corner_radius=6,
                                       progress_color=LAVENDER, fg_color="#E3D7FA",
                                       mode="indeterminate")
        self.prog.set(0)
        # 待機中は隠す（診断中だけ出す）
        self._prog_shown = False

    def _show_prog(self, show):
        if show and not self._prog_shown:
            self.prog.pack(fill="x", padx=16, pady=(0, 10))
            self.prog.start()
            self._prog_shown = True
        elif not show and self._prog_shown:
            self.prog.stop()
            self.prog.pack_forget()
            self._prog_shown = False

    # ---- 本体（モデル一覧 ↔ 結果 を切替表示）----
    def _build_body(self):
        self.body = ctk.CTkScrollableFrame(self, fg_color=CARD, corner_radius=18)
        self.body.pack(fill="both", expand=True, padx=16, pady=(6, 16))

    def _clear_body(self):
        for w in self.body.winfo_children():
            w.destroy()
        self._rows = {}

    # ---- 🌐 日英トグル ----
    def toggle_language(self):
        global LANG
        LANG = "en" if LANG == "ja" else "ja"
        for w in self.winfo_children():
            w.destroy()
        self._rows = {}
        self.title(t("app_title"))
        self._build_header()
        self._build_gpu()
        self._build_actionbar()
        self._build_body()
        # 取得済みデータがあれば再フェッチせず一覧を出し直す（選択も維持）
        if self._gpu or self._models is not None:
            self._apply_load(self._gpu, self._models, self._loaded_gb)
        else:
            self.after(50, self._reload)

    # ─────────────────────────────────────────────
    #  読み込み（GPU＋モデル一覧）
    # ─────────────────────────────────────────────
    def _reload(self):
        if self._running:
            return
        self.status_lbl.configure(text=t("status_loading"))
        threading.Thread(target=self._load_worker, daemon=True).start()

    def _load_worker(self):
        gpu = get_gpu_info()
        models = get_models()
        loaded = ollama_loaded_vram_gb()
        self.after(0, lambda: self._apply_load(gpu, models, loaded))

    def _apply_load(self, gpu, models, loaded=0.0):
        self._gpu = gpu
        self._loaded_gb = loaded
        if gpu:
            pct = gpu["used"] / gpu["total"] * 100 if gpu["total"] else 0
            col = self._usage_color(pct)
            self.gpu_name.configure(text=t("gpu_name_fmt", name=gpu["name"]))
            self.gpu_gauge.configure(text=t("gpu_gauge_fmt", used=gpu["used"] / 1024,
                                           total=gpu["total"] / 1024, pct=pct), text_color=col)
            self.gpu_bar.configure(progress_color=col)
            self.gpu_bar.set(min(pct / 100, 1.0))
            self.gpu_sub.configure(text=t("gpu_sub_fmt", free=gpu["free"] / 1024,
                                         util=gpu["util"], temp=gpu["temp"]))
        else:
            self.gpu_name.configure(text=t("gpu_na"))

        self._models = models
        if isinstance(models, list):
            self._models = sorted(models, key=lambda m: m.get("size", 0))  # 小→大で並べると境界が見える
        self.status_lbl.configure(text="")
        self._show_model_list()

    # ─────────────────────────────────────────────
    #  モデル一覧ビュー
    # ─────────────────────────────────────────────
    def _effective_free(self):
        """新しくOllamaモデルを乗せられる枠(GB)＝空き＋今ロード中のOllamaモデル(退く分)。"""
        if not self._gpu:
            return 0.0
        return self._gpu["free"] / 1024 + self._loaded_gb

    def _verdict(self, gb):
        """サイズ(GB)→ (バッジ文言, 色)。今のOllamaモデルは入れ替わる前提で判定。"""
        if not self._gpu:
            return t("verdict_nogpu"), SUB
        need = gb + OVERHEAD_GB
        total = self._gpu["total"] / 1024
        eff = self._effective_free()        # ←ここが肝。空きだけでなく退くモデル分も足す
        if need <= eff:
            return t("verdict_ok"), C_OK
        if need <= total:
            return t("verdict_warn"), C_HIGH    # カードには乗るが、他アプリのVRAMを空ける必要あり
        return t("verdict_crit"), C_CRIT

    def _show_model_list(self):
        self._clear_body()
        self.start_btn.configure(state="disabled")
        ctk.CTkLabel(self.body, text=t("q_pick"),
                     font=APP_BOLD, text_color=INK).pack(anchor="w", padx=12, pady=(10, 2))
        if self._gpu:
            eff = self._effective_free()
            note = t("fit_note", eff=eff)
            if self._loaded_gb > 0.05:
                note += t("fit_note_detail", free=self._gpu["free"] / 1024, loaded=self._loaded_gb)
            note += t("fit_note_tail")
            ctk.CTkLabel(self.body, text=note, font=SM_FONT, text_color=SUB).pack(
                anchor="w", padx=12, pady=(0, 4))

        if self._models is None:
            ctk.CTkLabel(self.body, text=t("ollama_down"),
                         font=SM_FONT, text_color=C_HIGH).pack(anchor="w", padx=12, pady=10)
            return
        if not self._models:
            ctk.CTkLabel(self.body, text=t("no_models"),
                         font=SM_FONT, text_color=SUB).pack(anchor="w", padx=12, pady=10)
            return

        for m in self._models:
            self._model_row(m)

        # 選択が一覧に残ってれば再ハイライト
        if self._selected and self._selected.get("name") in self._rows:
            self._select(self._selected)
        else:
            self._selected = None
            self.sel_lbl.configure(text=t("sel_prompt"))

    def _model_row(self, m):
        name = m.get("name", "?")
        gb = m.get("size", 0) / 1024**3
        vtxt, vcol = self._verdict(gb)
        think = is_thinking_model(name)

        row = ctk.CTkFrame(self.body, fg_color=ROW_BASE, corner_radius=12,
                           border_width=2, border_color=ROW_LINE)
        row.pack(fill="x", padx=6, pady=3)
        row.grid_columnconfigure(0, weight=1)

        left = ctk.CTkFrame(row, fg_color="transparent")
        left.grid(row=0, column=0, sticky="w", padx=12, pady=8)
        ctk.CTkLabel(left, text=(f"💭 {name}" if think else name), font=APP_BOLD,
                     text_color=INK, anchor="w").pack(anchor="w")
        sub = t("row_sub", gb=gb, need=gb + OVERHEAD_GB)
        if think:
            sub += t("row_sub_think")
        ctk.CTkLabel(left, text=sub, font=SM_FONT, text_color=SUB, anchor="w").pack(anchor="w")

        ctk.CTkLabel(row, text=vtxt, font=("Yu Gothic UI", 15, "bold"),
                     text_color=vcol).grid(row=0, column=1, sticky="e", padx=14)

        self._bind_click(row, lambda mm=m: self._select(mm))
        self._rows[name] = row

    def _bind_click(self, widget, fn):
        widget.bind("<Button-1>", lambda e: fn())
        for ch in widget.winfo_children():
            self._bind_click(ch, fn)

    def _select(self, m):
        self._selected = m
        name = m.get("name", "?")
        self.sel_lbl.configure(text=t("sel_current", name=name))
        self.start_btn.configure(state="normal")
        for nm, row in self._rows.items():
            row.configure(border_color=(PINK if nm == name else ROW_LINE),
                          fg_color=(PINK_SOFT if nm == name else ROW_BASE))

    @staticmethod
    def _usage_color(pct):
        if pct >= 95:
            return C_CRIT
        if pct >= 90:
            return C_HIGH
        if pct >= 80:
            return C_WARN
        return C_OK

    # ─────────────────────────────────────────────
    #  診断
    # ─────────────────────────────────────────────
    def _start(self):
        if self._running or not self._selected:
            return
        model = self._selected.get("name")
        self._running = True
        self.start_btn.configure(state="disabled", text=t("btn_start_running"))
        self.refresh_btn.configure(state="disabled")
        self.status_lbl.configure(text=t("status_diagnosing", model=model))
        self._show_prog(True)
        self._clear_body()
        ctk.CTkLabel(self.body, text=t("testing"),
                     font=SM_FONT, text_color=SUB).pack(anchor="w", padx=12, pady=12)
        threading.Thread(target=self._run_worker, args=(model,), daemon=True).start()

    def _run_worker(self, model):
        # 内部キーは安定値（think_on/think_off/normal）。表示名は _label_for() で都度ローカライズ。
        results = []
        if is_thinking_model(model):
            results.append(("think_on", run_inference(model, True)))
            results.append(("think_off", run_inference(model, False)))
        else:
            results.append(("normal", run_inference(model, None)))
        ps = ollama_ps_one(model)
        gpu = get_gpu_info() or self._gpu
        loaded = ollama_loaded_vram_gb()
        self.after(0, lambda: self._show_results(model, results, ps, gpu, loaded))

    @staticmethod
    def _label_for(key):
        return {"think_on": t("label_think_on"),
                "think_off": t("label_think_off"),
                "normal": t("label_normal")}.get(key, key)

    def _show_results(self, model, results, ps, gpu, loaded=0.0):
        self._show_prog(False)
        self._running = False
        self._gpu = gpu
        self._loaded_gb = loaded
        self.start_btn.configure(state="normal", text=t("btn_start"))
        self.refresh_btn.configure(state="normal")
        self.status_lbl.configure(text=t("status_done"))

        self._clear_body()
        ctk.CTkButton(self.body, text=t("btn_back"), font=SM_FONT, height=30,
                      fg_color=LAVENDER, hover_color="#9B7BE0", text_color="white",
                      corner_radius=12, command=self._show_model_list).pack(
            anchor="w", padx=8, pady=(8, 4))
        ctk.CTkLabel(self.body, text=t("result_head", model=model), font=APP_BOLD,
                     text_color=INK).pack(anchor="w", padx=12, pady=(2, 4))

        err = next((r[1]["err"] for r in results if r[1].get("err")), None)
        if err:
            self._result_card(t("err_card_title"), [(C_CRIT, err)])

        if ps:
            sv, st = ps.get("size_vram", 0), ps.get("size", 0)
            if st > 0:
                ratio = sv / st * 100
                col = C_OK if ratio > 90 else (C_WARN if ratio > 50 else C_CRIT)
                self._result_card(t("vram_card_title"), [
                    (INK, t("vram_onload", gb=sv / 1024**3)),
                    (INK, t("vram_total", gb=st / 1024**3)),
                    (col, t("vram_ratio", ratio=ratio)),
                ], bar=min(ratio / 100, 1.0), bar_color=col)

        for key, r in results:
            rows = []
            if r["think"]:
                rows.append((INK, t("r_think_time", s=r["think"])))
            if r["ttft"] is not None:
                rows.append((INK, t("r_ttft", s=r["ttft"])))
            if r["gen"] is not None:
                rows.append((INK, t("r_gen", s=r["gen"])))
            rows.append((INK, t("r_total", s=r["total"])))
            rows.append((INK, t("r_tokens", n=r["tokens"])))
            if r["tps"]:
                tcol = C_OK if r["tps"] >= 15 else (C_WARN if r["tps"] >= 5 else C_CRIT)
                rows.append((tcol, t("r_tps", tps=r["tps"])))
            if r["avg_util"] is not None:
                rows.append((INK, t("r_util", u=r["avg_util"])))
            self._result_card(t("speed_card_title", label=self._label_for(key)), rows)

        if len(results) >= 2:
            d = dict(results)
            r_on, r_off = d.get("think_on"), d.get("think_off")
            if r_on and r_off:
                diff = r_on["total"] - r_off["total"]
                if diff > 10:
                    msg, col = t("think_diff_crit", d=diff), C_CRIT
                elif diff > 3:
                    msg, col = t("think_diff_warn", d=diff), C_WARN
                else:
                    msg, col = t("think_diff_ok", d=abs(diff)), C_OK
                self._result_card(t("think_card_title"), [
                    (INK, t("think_on_total", s=r_on["total"])),
                    (INK, t("think_off_total", s=r_off["total"])),
                    (col, msg),
                ])

        ok, bad = diagnose(gpu, model, results, ps)
        rows = [(C_OK, m) for m in ok] + [(INK, m) for m in bad]
        if not bad:
            rows.append((C_OK, t("overall_noproblem")))
        self._result_card(t("overall_title"), rows, accent=PINK)

    def _result_card(self, title, rows, bar=None, bar_color=C_OK, accent=LAVENDER):
        card = ctk.CTkFrame(self.body, fg_color=ROW_BASE, corner_radius=14)
        card.pack(fill="x", padx=6, pady=5)
        ctk.CTkLabel(card, text=title, font=APP_BOLD, text_color=accent,
                     anchor="w").pack(anchor="w", padx=14, pady=(10, 2))
        if bar is not None:
            b = ctk.CTkProgressBar(card, height=12, corner_radius=6,
                                   progress_color=bar_color, fg_color=PINK_SOFT)
            b.set(bar)
            b.pack(fill="x", padx=14, pady=(2, 6))
        for col, text in rows:
            ctk.CTkLabel(card, text=text, font=APP_FONT, text_color=col,
                         anchor="w", justify="left", wraplength=540).pack(
                anchor="w", padx=14, pady=1)
        ctk.CTkLabel(card, text="", font=("Yu Gothic UI", 2)).pack()


if __name__ == "__main__":
    DiagApp().mainloop()

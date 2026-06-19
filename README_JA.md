<div align="center">

# 🔍 VRAMaぴょん診断

**どれが乗る？このモデルなんで遅いの？ — をワンショットで答えるよ。**

ローカルの **Ollama** モデルを Windows でかわいく一発診断。全モデルの「乗る？ギリギリ？乗らない？」が一覧で一目（✅余裕／⚠️要整理／🔴乗らない）、選べば実際に推論を走らせて速さとボトルネックまで見てくれる。

<img src="https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white" alt="Python">
<img src="https://img.shields.io/badge/GUI-CustomTkinter-9b6bd6" alt="CustomTkinter">
<img src="https://img.shields.io/badge/OS-Windows-0078D6?logo=windows&logoColor=white" alt="Windows">
<img src="https://img.shields.io/badge/LLM-Ollama-000000?logo=ollama&logoColor=white" alt="Ollama">
<img src="https://img.shields.io/badge/GPU-NVIDIA-76B900?logo=nvidia&logoColor=white" alt="NVIDIA">
<img src="https://img.shields.io/badge/%E3%83%A9%E3%82%A4%E3%82%BB%E3%83%B3%E3%82%B9-%E5%88%A9%E7%94%A8%E8%A6%8F%E7%B4%84%E3%82%92%E3%81%BF%E3%81%A6%E3%81%AD-lightgrey" alt="License">
<img src="https://img.shields.io/badge/made%20with-%F0%9F%90%BE-EA4C9D" alt="made with paw">

**日本語** ｜ [English](README.md)

</div>

---

## ✨ これなに？

ローカルLLMを使ってると、いつも2つ聞きたくなる ——「このモデル、うちのVRAMに乗るの？」と「なんか遅い気がするの、なんで？」。

**VRAMaぴょん診断** はその両方に答えるよ：

- 📋 **ドロップダウンじゃなくて一覧。** 持ってるモデルを小さい順に並べて、それぞれ ✅**余裕** ／ ⚠️**要整理** ／ 🔴**乗らない** をバッジ表示。「うちのカードがどこまで飲み込めるか」の境界がひと目で見える。
- 🔍 **本物のベンチマーク。** 選んだモデルで実際に推論を走らせて、最初の文字までの時間・tokens/秒・GPU平均使用率を計測 → ボトルネックがどこかを可愛く判定。

これは **[VRAMaぴょん](https://github.com/usacyu/VRAMaPyon)** 🐾 の相棒ツール。あっちは “受け身のライブ監視”（誰がVRAM食ってる？手放す）、こっちは “能動的なワンショット診断”（このモデル速い？なぜ遅い？）。性格が逆だから**わざと別ツール**にしてあって、VRAMaぴょんの 🔍**詳しく診断** ボタンから起動できる。

<div align="center">
<img src="完成_モデル一覧.png" width="420" alt="モデル一覧とフィットバッジ">
</div>

## 🖥 画面

上にGPUカード（VRAM 使用/空き・使用率・温度）、その下に各モデルがカードで並んで、フィットバッジと必要VRAMを表示。フィット判定は賢くて、**今ロード中のモデルは入れ替わる前提**で計算するから、「新しく乗せられる枠」には今のモデルが退く分も含まれてる。

モデルを選んで **🔍 診断スタート** を押すと、同じ画面が結果ビューに切り替わる。UIは日英どっちもOK（🌐ボタン）。

<div align="center">
<img src="完成_診断結果.png" width="420" alt="診断結果">
&nbsp;&nbsp;
<img src="完成_英語版.png" width="420" alt="英語版UI">
</div>

## 🌟 機能

| 機能 | 説明 |
|---|---|
| 📋 フィットが一目 | 全モデルを一覧（小→大）で ✅余裕 / ⚠️要整理 / 🔴乗らない、サイズ＋必要VRAM付き |
| 🧠 賢い判定 | *実効空き* VRAM ＝ 今の空き **＋** ロード中モデルが退く分、で判定 |
| 🔄 再チェック | 何か解放した後に空きVRAMを取り直して、乗るようになったか確認 |
| 🔍 本物のベンチ | 実際に推論を走らせて 最初の文字まで・生成時間・tokens/秒・生成トークン数を計測 |
| 🎮 GPU使用率 | 推論*中*のGPU負荷をサンプリング → 低ければ CPU/RAM ボトルネックを示唆 |
| 💭 思考ON/OFF | 思考モデル（qwen3 / qwq / deepseek-r1·r2 / marco-o1）は `/think` と `/no_think` を比較して、思考が待つ価値あるか教える |
| 📋 総合診断 | ✅/⚠️/🔴 でやさしくまとめ：VRAM余裕・GPU乗り率・速度・GPU使用率・思考オーバーヘッド |
| 🌐 日英切替 | UI全体をその場で切り替え |
| 🎀 ポップ＆キュート | VRAMaぴょんと同じ可愛いデザイン |

## 💻 動作環境

| 項目 | 内容 |
|---|---|
| OS | Windows 10 / 11 |
| Python | 3.10+ |
| LLM | [Ollama](https://ollama.com/) がローカルで起動（既定 `http://localhost:11434`）＋モデルが1個以上 |
| GPU | GPUカード＆使用率には NVIDIA GPU（`nvidia-smi`）。無くてもモデル一覧は動く |
| ライブラリ | `customtkinter`（初回起動時に自動インストール）だけ。Ollama通信はstdlibの`urllib`で完結 |

## 🚀 つかい方

```bash
# 起動
python VRAMaPyonDiagnostics.py
```

初回起動時、`customtkinter` が無ければ自動でインストールするよ。

> 💡 すでに **[VRAMaぴょん](https://github.com/usacyu/VRAMaPyon)** を使ってる？ あっちの 🔍**詳しく診断** ボタンを押すだけ。このツールを自動で見つけて起動してくれるよ。

## 🔍 診断のしくみ

1. **モデルを選ぶ**（乗るかどうかはバッジが教えてくれてる）。
2. 短いプロンプトで実際に1回推論を走らせ、ストリームを受けながら全部計測。
3. 思考モデルなら2回走らせる（思考ON／OFF）→ 合計時間を比較。
4. **VRAM乗り具合**・**速度**・（あれば）**思考モード比較**・**総合診断** のカードが出る。

こんなことを指摘するよ：

- 🔴 **生成が遅い（5t/s未満）** → GPUが仕事してないかも。
- 🔴 **推論中のGPU使用率が低い** → CPU/RAMがボトルネック（モデルがVRAMからはみ出てる）。
- ⚠️ **モデルの一部がRAMに溢れてる** → 遅くなる。VRAMを空けて再チェック。
- 💡 **思考でかなり時間が伸びる** → OpenWebUIで `/no_think` か、モデル設定で思考OFFがおすすめ。

## 🔧 こまったとき

| 症状 | チェック |
|---|---|
| 「Ollamaに繋がらない」 | Ollamaを起動してから🔄を押す |
| モデルが出ない | 先にモデルを入れる（例 `ollama pull llama3.2`） |
| GPUカードが取れない表示 | `nvidia-smi`が無い（非NVIDIA）。モデル一覧は動くよ |
| ⚠️要整理 のモデル | カードには乗るけど、他アプリのVRAMを空ける必要あり |

## 🙏 クレジット

- [Ollama](https://ollama.com/) — このツールが話しかけるローカルLLMランタイム
- [CustomTkinter](https://customtkinter.tomschimansky.com/) — GUIフレームワーク
- [NVIDIA System Management Interface](https://developer.nvidia.com/system-management-interface) — GPU情報＆使用率
- [VRAMaぴょん](https://github.com/usacyu/VRAMaPyon) — ライブ監視の相棒 🐾

## 📜 利用条件・免責

- 本ソフトの著作権は作者に帰属します（All rights reserved）。
- 自分のマシンでの個人利用・いじって遊ぶのは歓迎。**無断の再配布や改変版の公開はご遠慮ください**（やりたいときは一声かけてね！）。
- 自己責任でご利用ください。本ソフトの使用により生じた損害について作者は責任を負いません。

---

<div align="center">

🔍 **VRAMaぴょん診断** — どれが乗るか、なんで遅いか、ひと目で。

</div>

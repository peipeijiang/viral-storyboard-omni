# Viral Storyboard Omni

[中文](./README.md) · [English](./README_EN.md)

[![Validate](https://github.com/peipeijiang/viral-storyboard-omni/actions/workflows/validate.yml/badge.svg)](https://github.com/peipeijiang/viral-storyboard-omni/actions/workflows/validate.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](./LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB.svg)](https://www.python.org/)

一个完全独立的 Codex Skill：分析本地爆款短视频，提炼可迁移的核心创意，重新设计并生成六格故事板，编译导演级镜头合同与连续性约束，预览或提交 `omni_flash-10s`，最后通过技术与视觉质检决定是否进行单变量重拍。

它复刻的是爆款的注意力机制、因果结构、情绪曲线和节奏原则，而不是原片人物、场景或构图。**原片分析帧仅用于理解，绝不会作为视频生成参考图提交。**

## 工作流程

```mermaid
flowchart LR
    A["本地参考视频"] --> B["语义关键帧 + 本地 ASR"]
    B --> C["爆款 DNA"]
    C --> D["全新创意方案"]
    D --> E["六张原创 9:16 画面"]
    E --> F["生成故事板"]
    F --> G["镜头合同 + 连续性账本"]
    G --> H["Omni Flash 10s 预览 / 提交"]
    H --> I["技术 + 视觉 QA"]
    I --> J["单变量重拍"]
```

## 八项核心能力

| 能力 | 作用 | 主要产物 |
|---|---|---|
| 语义视频分析 | 根据运动量、画面新颖度和叙事角色选取六个关键时刻，而非机械等距截图 | `source-analysis.json`、原片分析板 |
| 本地语音识别 | 使用 `whisper.cpp` 在本机提取对白与节奏线索，视频无需上传到 ASR 服务 | `transcript.json` |
| 爆款 DNA 提炼 | 分离 Hook、冲突、升级、Payoff、循环点以及“保留/改变”边界 | `viral-dna.json` |
| 原创故事重构 | 更换人物、环境、道具、动作、对白与构图，同时保留抽象传播机制 | `creative-plan.json` |
| 全新六格故事板 | 将六张原创竖图组装成生成用故事板，并通过感知指纹阻止原片帧混入 | `variant-01.png`、三张生成参考图 |
| 镜头合同与连续性账本 | 为每个镜头约束机位、调度、起止状态、锚点、声音、验收条件及跨镜头状态 | `architecture.json` |
| 安全预览与付费提交 | 固定编译为 9:16、10 秒、三参考图的 `omni_flash-10s` 请求；默认仅预览 | `ugc_prompts.json`、`project-state.json`、MP4 |
| 视觉 QA 与单变量重拍 | 同时检查技术参数、剧情完成度、连续性、物理合理性、参考泄漏和原创度 | `qa.json`、`visual-assessment.json`、`retake-plan.json` |

## 安装

```bash
git clone https://github.com/peipeijiang/viral-storyboard-omni.git /tmp/viral-storyboard-omni
cp -R /tmp/viral-storyboard-omni/viral-storyboard-omni ~/.codex/skills/
```

如果使用 Codex Switcher，可将最后一行的目标目录改成 `~/.codex-switcher/skills/`。安装或更新后，重新加载 Codex 的 Skill 列表。

基础依赖：Python 3.10+、`ffmpeg`、`ffprobe` 和 `curl`。macOS 可通过 Homebrew 安装：

```bash
brew install ffmpeg whisper-cpp
mkdir -p ~/.cache/whisper.cpp
curl -L https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-base.bin \
  -o ~/.cache/whisper.cpp/ggml-base.bin

export WHISPER_CPP_BIN="$(command -v whisper-cli)"
export WHISPER_CPP_MODEL="$HOME/.cache/whisper.cpp/ggml-base.bin"
```

`whisper.cpp` 只负责本地语音识别；无对白视频可使用自动模式跳过。只有付费提交时才需要 `LK888_API_KEY`。

## 在 Codex 中使用

```text
使用 $viral-storyboard-omni，分析这个本地参考视频，提炼爆款 DNA，设计一套全新的六格故事板，并预览 10 秒 Omni Flash 请求。先不要提交。
```

Skill 会按 [完整执行规范](./viral-storyboard-omni/SKILL.md) 逐步产出文件，并在任何付费请求前等待明确授权。

## 命令行快速上手

以下命令均从仓库内的 Skill 目录运行：

```bash
cd viral-storyboard-omni
```

### 1. 分析原片

```bash
python scripts/build_storyboard.py /path/to/reference.mp4 \
  --output /path/to/run --start 0 --window 10 --asr auto
```

需要强制使用本地 ASR 时：

```bash
python scripts/build_storyboard.py /path/to/reference.mp4 \
  --output /path/to/run --asr required \
  --whisper-cli "$WHISPER_CPP_BIN" \
  --whisper-model "$WHISPER_CPP_MODEL"
```

检查 `analysis_images/source-board.png` 和 `transcript.json`。这些文件只作为分析证据，禁止用于生成参考图。

### 2. 提炼 DNA 并重构创意

按照 [爆款 DNA Schema](./viral-storyboard-omni/references/viral-dna-schema.md) 编写：

- `viral-dna.json`：核心机制、Hook、冲突、升级、Payoff、Loop、节奏、保留项与变更项；
- `creative-plan.json`：全新人物、场景、道具、动作、结局，以及与原机制的对应关系和相似度护栏。

### 3. 生成全新六格故事板

使用可用的图像生成服务，根据 `creative-plan.json` 分别生成 Hook、Setup、Trigger、Escalation、Climax、Payoff 六张 9:16 原创画面，再组装故事板：

```bash
python scripts/build_generation_board.py /path/to/run \
  frame-01.png frame-02.png frame-03.png \
  frame-04.png frame-05.png frame-06.png
```

脚本会检查原片帧指纹，输出故事板、Hook、Payoff 以及严格排序的三参考图清单。若人物、服装、空间、道具或动作状态不连续，应先重做图片。

### 4. 编写镜头合同并编译

参考 [PostPlus 方法](./viral-storyboard-omni/references/postplus-method.md) 与 [镜头架构 Schema](./viral-storyboard-omni/references/architecture-schema.md)，创建 `architecture.json`。六段镜头必须连续覆盖 0–10 秒，并让上一镜头的结束状态与下一镜头的开始状态一致。

```bash
python scripts/compile_package.py /path/to/run/architecture.json \
  --run-dir /path/to/run
```

### 5. 预览或提交 Omni Flash

默认只生成请求预览，不上传、不扣费：

```bash
python scripts/submit_omni.py /path/to/run --env-file /path/to/.env
```

只有在用户明确授权后才添加 `--submit`：

```bash
python scripts/submit_omni.py /path/to/run \
  --env-file /path/to/.env --submit
```

任务轮询中断时，应通过 `--resume-task TASK_ID` 恢复原任务，不能重复创建付费请求。

### 6. 质检与重拍

先生成确定性的技术证据与视频接触表：

```bash
python scripts/qa_video.py /path/to/run/videos/variant-01.mp4 \
  --run-dir /path/to/run --output-dir /path/to/run/qa
```

按照 [视觉 QA Schema](./viral-storyboard-omni/references/visual-qa-schema.md) 编写 `qa/visual-assessment.json`，再进行严格验证：

```bash
python scripts/qa_video.py /path/to/run/videos/variant-01.mp4 \
  --run-dir /path/to/run --output-dir /path/to/run/qa \
  --visual-assessment /path/to/run/qa/visual-assessment.json --strict
```

如未通过，只生成单变量重拍计划，不自动产生第二次费用：

```bash
python scripts/plan_retake.py /path/to/run/qa/qa.json \
  --architecture /path/to/run/architecture.json \
  --output /path/to/run/retake-plan.json
```

## 三张参考图的职责

| 顺序 | 参考图 | 控制内容 |
|---|---|---|
| Image 1 | Storyboard | 六个镜头的顺序、动作进程、构图与节奏 |
| Image 2 | Hook | 开场人物、环境、机位方向与物体位置 |
| Image 3 | Payoff | 最终变化、反应、证据画面与循环衔接 |

三张图都来自全新生成板。原片分析板、字幕、Logo、水印、平台 UI 和故事板网格不得进入最终视频。

## 安全与费用边界

- `--submit` 是付费请求的唯一开关，预览是默认行为。
- API Key 仅存放在环境变量或权限为 `600` 的本地环境文件中，禁止提交到 Git。
- 临时参考图上传是“持链接可访问”的公开形式，不要处理机密素材。
- 付费创建请求永不自动重试；恢复已有任务时必须复用 task ID。
- 使用者应确保有权分析和改编参考素材，并避免复刻受保护的人物身份、商标和独特视觉资产。

## 项目结构

```text
.
├── README.md
├── README_EN.md
├── LICENSE
├── tests/
└── viral-storyboard-omni/
    ├── SKILL.md
    ├── scripts/
    └── references/
```

## 测试

```bash
python -m py_compile viral-storyboard-omni/scripts/*.py
```

仓库内仍保留早期 v1 单元测试样例；在完成 v2 接口迁移前，不应把它们作为当前版本的通过标准。

## 方法来源

本项目借鉴了 [Claude Video](https://github.com/bradautomates/claude-video) 的视频理解与工作流组织思路、[Seedance 2.0](https://github.com/Emily2040/seedance-2.0) 的导演化镜头控制与连续性思路，以及 PostPlus 风格的六格结构和参考图职责划分。当前仓库是独立实现，运行时不依赖上述仓库或其他 Skill。

## License

[MIT](./LICENSE)

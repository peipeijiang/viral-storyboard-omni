<div align="center">

# Viral Storyboard Omni

把一条有权使用的短视频，转化为可审计的创意复刻或原版复刻工作流：本地 Whisper、故事版、导演合同、Omni Flash 10 秒生成与多模态 QA。

**简体中文** · [English](README.en.md)

[![Validate](https://img.shields.io/github/actions/workflow/status/peipeijiang/viral-storyboard-omni/validate.yml?branch=main&style=for-the-badge&label=Validate)](https://github.com/peipeijiang/viral-storyboard-omni/actions/workflows/validate.yml)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![MIT License](https://img.shields.io/github/license/peipeijiang/viral-storyboard-omni?style=for-the-badge)](LICENSE)

</div>

`viral-storyboard-omni` 是一个面向 Codex 的 schema v3 Skill。它先要求用户明确选择复刻模式并确认素材权利，再将源视频编译为结构化分析、参考图合同、逐镜导演合同、生成提示词和验收证据。目标模型固定为 `omni_flash-10s`，输出规格固定为 10 秒、9:16。

## 先选择复刻模式

| | 创意复刻 `creative_adaptation` | 原版复刻 `faithful_replication` |
|---|---|---|
| 核心目标 | 提取通用 Viral DNA，重新设计人物、场景、道具与视觉外壳 | 尽量复原原片的镜头顺序、时间、构图、运镜、动作、物体关系、节奏和语音时间 |
| 保留内容 | 注意力机制、进度机制、价值交付和节奏原则 | 每个源片段中有证据的视觉与声音事实 |
| 可修改内容 | 新创意方案中明确设计的内容 | 仅限用户写入 `authorized_mutations` 的项目 |
| 源视频关键帧 | 只参与分析，不提交给视频模型 | 在权利确认后可作为 binding 参考图直接提交 |
| 故事版 | 使用产品原生参考图，或一次生成完整新故事版后拆格 QA | 默认直接使用源片六张关键帧；必要时换成更准确的源对齐帧 |
| 特有产物 | `creative-plan.json` | `source-segments.json`，连续覆盖 0.0–10.0 秒 |

两种模式不能混用。Skill 不会替用户猜测模式，也不会在未确认素材权利时开始分析。

## 60 秒开始

### 安装

```bash
git clone https://github.com/peipeijiang/viral-storyboard-omni.git
cp -R viral-storyboard-omni/viral-storyboard-omni ~/.agents/skills/
```

运行依赖：Python 3.10+、`ffmpeg`、`ffprobe`、`curl`、本地 `whisper-cli` 和本地 ggml Whisper 模型。每次运行都必须完成本地 ASR，包括看起来没有对白的视频；脚本不会联网下载 Whisper 模型。

### 直接交给 Codex

创意复刻：

```text
使用 $viral-storyboard-omni 对这个我有权处理的参考视频做创意复刻。
先完成本地 Whisper 和逐段状态审计，只保留抽象 Viral DNA；人物、场景、道具、构图和对白全部重新设计。
生成故事版和 10 秒 9:16 Omni Flash 导演合同，预览后等我明确批准再付费提交。
```

原版复刻：

```text
使用 $viral-storyboard-omni 对这个我有权复刻的参考视频做原版复刻。
逐段保持镜头顺序、时间、构图、运镜、动作、物体关系、节奏和语音时间；只把产品替换为我提供的产品，其他变化都不授权。
直接用源片关键帧建立 binding 故事版，预览后等我明确批准再付费提交。
```

## 完整工作流

```mermaid
flowchart TD
    A["本地源视频"] --> B{"人工门禁：选择模式<br/>并确认素材权利"}
    B --> C["本地 Whisper ASR<br/>ffmpeg / ffprobe"]
    C --> D["逐帧状态审计 + 全片段描述<br/>source-analysis / transcript / Viral DNA"]
    D --> E{"模式分流"}
    E -->|创意复刻| F["creative-plan<br/>保留机制，重做视觉外壳"]
    E -->|原版复刻| G["source-segments<br/>源片事实 + 授权变更白名单"]
    F --> H{"故事版来源"}
    G --> H
    H -->|已有准确参考| I["选择产品原生帧或源片关键帧"]
    H -->|需要新视觉故事| J["一次生成完整 3×2 / 3×3 故事版"]
    I --> K["合成故事板 + 拆格 QA<br/>entry / closure / reference manifest"]
    J --> K
    K --> L["导演合同 architecture.json<br/>1–12 个连续镜头 + 连续性/组件事件账本"]
    L --> M["compile_package.py<br/>一致性锁 + 禁止项 + 精确音频合同"]
    M --> N{"人工检查预览<br/>是否批准付费生成？"}
    N -->|否| L
    N -->|是| O["submit_omni.py<br/>LK888 omni_flash-10s"]
    O --> P["MP4 + task state + cost evidence"]
    P --> Q["技术 QA + 多模态视觉 QA"]
    Q --> R{"技术通过且每项 ≥ 4/5？"}
    R -->|是| S["交付视频、提示词、合同与 QA 证据"]
    R -->|否| T["plan_revision.py<br/>按根因扩大修订范围"]
    T --> U{"人工批准修订与再次付费？"}
    U -->|修订| K
    U -->|停止| V["保留失败证据与修订计划"]

    W["设计方法来源（非运行依赖）<br/>Codex-Skills / seedance-storyboard-skill<br/>postplus-skills / AI-Prompts"] -.-> K

    classDef gate fill:#fff2cc,stroke:#b8860b,color:#222;
    classDef local fill:#e8f3ff,stroke:#3973ac,color:#222;
    classDef paid fill:#fde9e7,stroke:#c33,color:#222;
    classDef output fill:#e7f6e7,stroke:#398439,color:#222;
    class B,E,H,N,R,U gate;
    class A,C,D,F,G,I,J,K,L,M,Q,T,W local;
    class O paid;
    class P,S,V output;
```

其中四套参考 Skill 只提供故事版与提示词方法论，已整理进 [`integrated-storyboard-prompt-method.md`](viral-storyboard-omni/references/integrated-storyboard-prompt-method.md)；它们不是运行时依赖。

## v3 的核心约束

| 约束 | v3 如何执行 |
|---|---|
| 强制本地语音识别 | `build_storyboard.py` 必须得到完成状态的本地 Whisper 结果，编译器再次校验 `transcript.json` |
| 通用 Viral DNA | 不强迫所有视频套用 Hook/Conflict/Escalation；使用 `entry_signal`、`viewer_contract`、`progression_engine`、`value_delivery`、`temporal_pattern`、`closure_strategy` 与 `core_mechanism`，tension/escalation 可为空 |
| 全片段描述 | 原版复刻按剪辑、动作、镜头、物体状态和音频变化分段；六张关键帧不能替代片段合同 |
| 可审计参考图 | 每张图标记 `binding`、`inspiration-only` 或 `excluded`，并声明 `must_control`、`may_learn`、`must_not_copy`、`must_not_render` |
| 导演级提示词 | 1–12 个连续镜头精确覆盖 0.0–10.0 秒，包含起止状态、动作、镜头、节奏、声音、正向一致性锁和针对性禁止项 |
| 付费安全 | 默认只预览；`--submit` 需要明确授权；付费创建请求不会自动重试，已有任务只能用 task ID 续查 |
| QA 闭环 | 技术 QA 与模式专属视觉 QA 都通过后才交付；失败后做根因修订，不再使用“单变量重拍” |

### 同一物理模块只能安装一次

对于悬浮拼装、积木式增长和多产品依次搭建，v3 使用稳定的 `component_id` 和组件事件账本：

- 每个组件只有一个 `install_shot`，且 `installation_count` 必须等于 `1`；
- 每个镜头分别声明 `already_installed_ids` 与 `new_component_ids`；
- 已安装组件必须持续存在，不能再次下降、吸附、卡合、变形或重复安装；
- 同义标签如果指向同一物理模块，必须先合并成一个组件 ID；
- 完整产品可以作为刚体移动、旋转或退到后景，但这必须标记为整品移动，不能伪装成第二次安装；
- 多个完成产品可以前后错开并局部重叠，但不能完全遮挡，人物与其所属产品的空间关系需要写入连续性账本。

编译器会拒绝组件账本与镜头事件不一致的合同，视觉 QA 还会对生成视频进行第二次检查。

## 故事版与参考图策略

默认采用六个 9:16 锚点组成 3×2 故事板。多产品依次拼装时，如果六格无法保留每个产品的开始、增长和完成状态，可以升级为 3×3 九宫格。

- 有准确产品图时，优先选择产品原生帧并直接合成故事板，避免多一次图像生成造成产品漂移。
- 必须创造新故事时，一次生成完整故事板，再拆成独立面板检查身份、几何、构图和状态链；默认不逐张生成。
- 原版复刻默认使用源视频关键帧作为 binding 面板。
- 提交给视频模型的是一张复合故事板，以及开场帧和收束帧；网格和分隔线被明确禁止出现在视频里。

## 命令行流程

以下命令在 `viral-storyboard-omni/` 目录内执行。

### 1. 分析与本地 Whisper

```bash
python scripts/build_storyboard.py VIDEO --output RUN_DIR \
  --mode creative_adaptation --confirm-source-rights --start 0 --window 10

python scripts/build_storyboard.py VIDEO --output RUN_DIR \
  --mode faithful_replication --confirm-source-rights --start 0 --window 10
```

自动发现失败时，显式传入本地模型：

```bash
python scripts/build_storyboard.py VIDEO --output RUN_DIR \
  --mode faithful_replication --confirm-source-rights \
  --whisper-cli /path/to/whisper-cli \
  --whisper-model /path/to/ggml-model.bin
```

然后按 schema 写入两种模式都需要的 `viral-dna.json`、`architecture.json`，以及创意模式的 `creative-plan.json` 或原版模式的 `source-segments.json`。

### 2. 构建生成故事板

```bash
# 创意复刻：传入 6 张或 9 张新帧/产品原生帧
python scripts/build_generation_board.py RUN_DIR FRAME_1 FRAME_2 FRAME_3 FRAME_4 FRAME_5 FRAME_6 \
  --mode creative_adaptation

# 原版复刻：默认读取已提取的 6 张源片关键帧
python scripts/build_generation_board.py RUN_DIR --mode faithful_replication
```

### 3. 编译、预览与提交

```bash
python scripts/compile_package.py RUN_DIR/architecture.json --run-dir RUN_DIR

# 只校验与预览，不上传、不付费
python scripts/submit_omni.py RUN_DIR --env-file /path/to/.env

# 得到用户本次明确付费授权后才执行
python scripts/submit_omni.py RUN_DIR --env-file /path/to/.env --submit

# 中断后续查已有任务；不会创建新任务
python scripts/submit_omni.py RUN_DIR --env-file /path/to/.env \
  --submit --resume-task TASK_ID
```

仅当服务商明确返回单参考图通道限制、完整故事板已经包含 binding 开场和结尾，并重新获得付费授权后，才可使用 `--reference-mode storyboard-only`。

### 4. QA 与根因修订

```bash
python scripts/qa_video.py RUN_DIR/videos/variant-01.mp4 \
  --run-dir RUN_DIR --output-dir RUN_DIR/qa

python scripts/qa_video.py RUN_DIR/videos/variant-01.mp4 \
  --run-dir RUN_DIR --output-dir RUN_DIR/qa \
  --visual-assessment RUN_DIR/qa/visual-assessment.json --strict

python scripts/plan_revision.py RUN_DIR/qa/qa.json \
  --architecture RUN_DIR/architecture.json \
  --output RUN_DIR/revision-plan.json
```

## 主要产物

| 产物 | 用途 |
|---|---|
| `source-analysis.json` / `transcript.json` | 模式、权利、本地 ASR 与源素材证据 |
| `source-segments.json` | 原版复刻的完整分段事实合同 |
| `viral-dna.json` / `creative-plan.json` | 通用注意力机制与创意模式的新外壳 |
| `generated_images/variant-01.png` / `generation_frames/` | 复合故事板与可单独检查的面板 |
| `reference-manifest.json` | 三张参考图的角色、约束和来源策略 |
| `architecture.json` | 逐镜导演合同、连续性账本和组件事件账本 |
| `ugc_prompts.json` / `request-architecture.json` | 已编译提示词与请求参数 |
| `project-state.json` | task ID、服务商状态、结果、余额变化和本地路径 |
| `qa/` / `revision-plan.json` | 技术证据、视觉评分与根因修订范围 |

## 费用、隐私与权利边界

> [!IMPORTANT]
> `submit_omni.py` 默认只做预览。只有用户针对当前版本明确批准付费生成后才能添加 `--submit`。超时或连接中断不能自动重试付费 POST；应使用已有 `TASK_ID` 续查。

> [!WARNING]
> 临时上传的参考图应视为“持链接可访问”。不要上传机密素材。API Key 只能放在环境变量或权限为 `0600` 的 env 文件中，不得提交到仓库。

> [!WARNING]
> 使用者必须拥有或取得分析、改编或复刻源视频及其中人物、产品、声音、音乐、商标和其他受保护元素的权利。原版复刻模式的技术能力不构成权利授权。

## 开发与验证

```bash
python -m py_compile viral-storyboard-omni/scripts/*.py
python -m unittest discover -s tests -v
python -m unittest discover -s viral-storyboard-omni/tests -v
```

仓库测试覆盖组件唯一安装、付费请求禁自动重试、密钥文件权限，以及创意复刻/原版复刻完整编译链。

## License

[MIT](LICENSE)

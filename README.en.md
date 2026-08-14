<div align="center">

# Viral Storyboard Omni

Turn a rights-cleared short video into an auditable creative adaptation or faithful replication workflow: local Whisper, storyboard, director contract, 10-second Omni Flash generation, and multimodal QA.

[简体中文](README.md) · **English**

[![Validate](https://img.shields.io/github/actions/workflow/status/peipeijiang/viral-storyboard-omni/validate.yml?branch=main&style=for-the-badge&label=Validate)](https://github.com/peipeijiang/viral-storyboard-omni/actions/workflows/validate.yml)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![MIT License](https://img.shields.io/github/license/peipeijiang/viral-storyboard-omni?style=for-the-badge)](LICENSE)

</div>

`viral-storyboard-omni` is a schema v3 Skill for Codex. It first requires an explicit replication mode and source-rights confirmation, then compiles the source into structured analysis, reference contracts, shot-level director contracts, generation prompts, and acceptance evidence. The target is fixed to `omni_flash-10s` at 10 seconds and 9:16.

## Choose a mode first

| | Creative adaptation `creative_adaptation` | Faithful replication `faithful_replication` |
|---|---|---|
| Goal | Extract generalized Viral DNA and redesign the people, setting, props, and visual shell | Reconstruct source shot order, timing, framing, camera, action, object relationships, rhythm, and speech timing as closely as possible |
| Preserved | Attention mechanism, progression engine, value delivery, and timing principle | Evidenced visual and audio facts from every source segment |
| Allowed changes | Content explicitly designed in the new creative plan | Only items listed by the user in `authorized_mutations` |
| Source keyframes | Analysis only; never submitted to the video model | May be submitted as binding references after rights confirmation |
| Storyboard | Product-native references, or one newly generated full board followed by split-panel QA | Uses six source keyframes by default; replace only with more accurate source-aligned frames |
| Mode-specific artifact | `creative-plan.json` | `source-segments.json`, contiguous across 0.0–10.0 seconds |

The modes cannot be mixed. The Skill never guesses the mode or begins source analysis before rights confirmation.

## 60-second quickstart

### Install

```bash
git clone https://github.com/peipeijiang/viral-storyboard-omni.git
cp -R viral-storyboard-omni/viral-storyboard-omni ~/.agents/skills/
```

Runtime requirements: Python 3.10+, `ffmpeg`, `ffprobe`, `curl`, a local `whisper-cli`, and a local ggml Whisper model. Local ASR must complete for every run, even when a video appears silent. The scripts never download a Whisper model from the network.

### Give the task to Codex

Creative adaptation:

```text
Use $viral-storyboard-omni to creatively adapt this reference video, which I have the right to process.
Run local Whisper and a segment-level state audit first. Preserve only generalized Viral DNA; redesign identities, setting, props, composition, and dialogue.
Build the storyboard and a 10-second 9:16 Omni Flash director contract. Preview it and wait for my explicit approval before paid submission.
```

Faithful replication:

```text
Use $viral-storyboard-omni to faithfully replicate this video, which I have the right to reproduce.
Preserve segment order, timing, composition, camera, actions, object relationships, rhythm, and speech timing. I authorize only replacing the product with my supplied product.
Use source keyframes as a binding storyboard. Preview it and wait for my explicit approval before paid submission.
```

## End-to-end workflow

```mermaid
flowchart TD
    A["Local source video"] --> B{"Human gate: choose mode<br/>and confirm source rights"}
    B --> C["Local Whisper ASR<br/>ffmpeg / ffprobe"]
    C --> D["Frame-level state audit + all segment descriptions<br/>source analysis / transcript / Viral DNA"]
    D --> E{"Mode branch"}
    E -->|Creative| F["creative-plan<br/>preserve mechanism, replace visual shell"]
    E -->|Faithful| G["source-segments<br/>binding source facts + mutation allowlist"]
    F --> H{"Storyboard source"}
    G --> H
    H -->|Accurate references exist| I["Select product-native or source keyframes"]
    H -->|A new visual story is needed| J["Generate one complete 3×2 / 3×3 board"]
    I --> K["Composite board + split-panel QA<br/>entry / closure / reference manifest"]
    J --> K
    K --> L["Director contract architecture.json<br/>1–12 contiguous shots + continuity/component ledgers"]
    L --> M["compile_package.py<br/>consistency locks + prohibitions + exact audio contract"]
    M --> N{"Human preview<br/>approve paid generation?"}
    N -->|No| L
    N -->|Yes| O["submit_omni.py<br/>LK888 omni_flash-10s"]
    O --> P["MP4 + task state + cost evidence"]
    P --> Q["Technical QA + multimodal visual QA"]
    Q --> R{"Technical pass and every score ≥ 4/5?"}
    R -->|Yes| S["Deliver video, prompts, contracts, and QA evidence"]
    R -->|No| T["plan_revision.py<br/>expand revision scope from the root cause"]
    T --> U{"Human approves revision<br/>and another paid run?"}
    U -->|Revise| K
    U -->|Stop| V["Preserve failure evidence and revision plan"]

    W["Design provenance, not runtime dependencies<br/>Codex-Skills / seedance-storyboard-skill<br/>postplus-skills / AI-Prompts"] -.-> K

    classDef gate fill:#fff2cc,stroke:#b8860b,color:#222;
    classDef local fill:#e8f3ff,stroke:#3973ac,color:#222;
    classDef paid fill:#fde9e7,stroke:#c33,color:#222;
    classDef output fill:#e7f6e7,stroke:#398439,color:#222;
    class B,E,H,N,R,U gate;
    class A,C,D,F,G,I,J,K,L,M,Q,T,W local;
    class O paid;
    class P,S,V output;
```

The four referenced Skill collections contribute storyboard and prompting methodology, consolidated in [`integrated-storyboard-prompt-method.md`](viral-storyboard-omni/references/integrated-storyboard-prompt-method.md). They are design provenance, not runtime dependencies.

## v3 guarantees

| Constraint | How v3 enforces it |
|---|---|
| Mandatory local transcription | `build_storyboard.py` requires completed local Whisper output; the compiler validates `transcript.json` again |
| Generalized Viral DNA | Videos are not forced into Hook/Conflict/Escalation. The schema uses `entry_signal`, `viewer_contract`, `progression_engine`, `value_delivery`, `temporal_pattern`, `closure_strategy`, and `core_mechanism`; tension and escalation may be absent |
| Full segment descriptions | Faithful mode segments on edits, actions, camera, object states, and audio changes; six keyframes never replace the segment contract |
| Auditable references | Every image is `binding`, `inspiration-only`, or `excluded`, with `must_control`, `may_learn`, `must_not_copy`, and `must_not_render` responsibilities |
| Director-grade prompts | 1–12 contiguous shots cover exactly 0.0–10.0 seconds with state chains, action, camera, rhythm, audio, positive consistency locks, and targeted prohibitions |
| Paid-run safety | Preview is the default; `--submit` requires explicit authorization; paid create requests are never automatically retried, and an existing task is resumed by ID |
| QA loop | Delivery requires technical QA and mode-specific visual QA; failures produce a root-cause revision plan instead of a “single-variable retake” |

### Each physical module is installed exactly once

For floating assembly, block-like growth, and sequential multi-product builds, v3 uses stable `component_id` values and a component-event ledger:

- every component has one `install_shot`, and `installation_count` must equal `1`;
- each shot declares `already_installed_ids` and `new_component_ids` separately;
- installed components persist and may not descend, snap, lock, morph, or install again;
- overlapping labels that name the same physical module must be consolidated into one component ID;
- a completed product may move, rotate, or recede as one rigid aggregate, but that must be classified as whole-product movement rather than another installation;
- completed products may use staggered depth and partial overlap, but may not fully occlude each other; character-to-product spatial ownership belongs in the continuity ledger.

The compiler rejects contracts whose shot events disagree with the ledger. Visual QA audits the generated video again.

## Storyboard and reference policy

The default board contains six 9:16 anchors in a 3×2 layout. A sequential multi-product assembly may use a 3×3 board when six panels cannot preserve every product's start, progression, and completion state.

- When accurate product images exist, select product-native frames and compose them directly to avoid an extra product-drift stage.
- When a new visual story is necessary, generate one complete board and then split it for identity, geometry, composition, and state-chain QA. Separate generation per panel is not the default.
- Faithful mode uses source keyframes as binding panels by default.
- The video model receives one composite board plus entry and closure frames. The prompt explicitly forbids rendering the grid or gutters.

## CLI workflow

Run these commands from `viral-storyboard-omni/`.

### 1. Analysis and local Whisper

```bash
python scripts/build_storyboard.py VIDEO --output RUN_DIR \
  --mode creative_adaptation --confirm-source-rights --start 0 --window 10

python scripts/build_storyboard.py VIDEO --output RUN_DIR \
  --mode faithful_replication --confirm-source-rights --start 0 --window 10
```

If auto-discovery fails, pass the local paths explicitly:

```bash
python scripts/build_storyboard.py VIDEO --output RUN_DIR \
  --mode faithful_replication --confirm-source-rights \
  --whisper-cli /path/to/whisper-cli \
  --whisper-model /path/to/ggml-model.bin
```

Then write the schema-backed `viral-dna.json` and `architecture.json`, plus `creative-plan.json` for creative mode or `source-segments.json` for faithful mode.

### 2. Build the generation board

```bash
# Creative: supply 6 or 9 new/product-native frames
python scripts/build_generation_board.py RUN_DIR FRAME_1 FRAME_2 FRAME_3 FRAME_4 FRAME_5 FRAME_6 \
  --mode creative_adaptation

# Faithful: use the six extracted source keyframes by default
python scripts/build_generation_board.py RUN_DIR --mode faithful_replication
```

### 3. Compile, preview, and submit

```bash
python scripts/compile_package.py RUN_DIR/architecture.json --run-dir RUN_DIR

# Validate and preview only: no upload and no charge
python scripts/submit_omni.py RUN_DIR --env-file /path/to/.env

# Run only after explicit approval for this paid generation
python scripts/submit_omni.py RUN_DIR --env-file /path/to/.env --submit

# Resume the existing task after interruption; do not create a new one
python scripts/submit_omni.py RUN_DIR --env-file /path/to/.env \
  --submit --resume-task TASK_ID
```

Use `--reference-mode storyboard-only` only after an evidenced provider one-reference limit, a board containing binding opening and closure panels, and fresh paid authorization.

### 4. QA and root-cause revision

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

## Main artifacts

| Artifact | Purpose |
|---|---|
| `source-analysis.json` / `transcript.json` | Mode, rights, local ASR, and source evidence |
| `source-segments.json` | Complete segment-level factual contract for faithful mode |
| `viral-dna.json` / `creative-plan.json` | Generalized attention mechanism and the new creative shell |
| `generated_images/variant-01.png` / `generation_frames/` | Composite storyboard and independently auditable panels |
| `reference-manifest.json` | Roles, constraints, and source policy for the three references |
| `architecture.json` | Shot-level director contract, continuity ledger, and component-event ledger |
| `ugc_prompts.json` / `request-architecture.json` | Compiled prompt and request parameters |
| `project-state.json` | Task ID, provider state, result, balance delta, and local paths |
| `qa/` / `revision-plan.json` | Technical evidence, visual scores, and root-cause revision scope |

## Cost, privacy, and rights boundaries

> [!IMPORTANT]
> `submit_omni.py` previews by default. Add `--submit` only after the user explicitly approves the current paid generation. A timeout or connection failure must not retry the paid POST; resume the known `TASK_ID` instead.

> [!WARNING]
> Treat temporary reference uploads as public-by-link. Do not upload confidential media. Keep API keys in environment variables or an env file with `0600` permissions, never in the repository.

> [!WARNING]
> Users must own or obtain the rights to analyze, adapt, or reproduce the source video and its people, products, voices, music, marks, and other protected elements. Faithful replication capability is not a grant of rights.

## Development and validation

```bash
python -m py_compile viral-storyboard-omni/scripts/*.py
python -m unittest discover -s tests -v
python -m unittest discover -s viral-storyboard-omni/tests -v
```

The test suite covers one-time component installation, paid-request retry safety, private key-file permissions, and complete creative/faithful compilation paths.

## License

[MIT](LICENSE)

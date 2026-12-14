# h3 compact loop

按主音轨切分 MiniMax H3 长视频任务，在低、高两轮采样中分别传递上一段尾部的潜空间信息。通过重叠帧约束片段交界，最后收集各段结果。

[节点索引](#catalog)　·　[示例工作流 ↗](https://github.com/allenflux/comfyui-workflow-checks/blob/main/workflows/121-audio-window.json)　·　[打包说明](PACKAGING.md)　·　[许可协议](LICENSE)　·　[原版说明](#original)

## 使用示例

```mermaid
flowchart LR
    A["载入完整主音轨"] --> B["设置分段与重叠帧数"] --> C["双阶段采样衔接前段"] --> D["汇总各段生成结果"]
    style A fill:#e0f2fe,stroke:#0284c7,color:#0c4a6e
    style B fill:#ede9fe,stroke:#8b5cf6,color:#4c1d95
    style C fill:#ede9fe,stroke:#8b5cf6,color:#4c1d95
    style D fill:#ccfbf1,stroke:#0d9488,color:#134e4a
```

## 安装与定位

接口参考版本 **1.0.4**　·　**3** 个节点　·　部署基线 **Linux x86_64 / Python 3.12 / ComfyUI 0.48.1**

在已配置对应 Registry 的 ComfyUI 环境中，使用以下命令安装指定版本。`--no-deps` 会跳过依赖安装，运行时使用镜像和包内提供的依赖。

```bash
comfy node install h3-compact-loop-offline@1.0.4 --mode local --no-deps --exit-on-fail
```

重启 ComfyUI 后，在画布上双击并搜索 **H3 分段循环开始**。导入 API 工作流时，用下表中的 `class_type` 核对节点标识。

<a name="catalog"></a>

## 节点索引

点击节点名查看接线图。蓝色表示必填项，橙色表示可选项，绿色表示输出。`COMBO` 表示下拉选择。端口较多时，图中每组展示前四项，完整顺序见图下方的表格。

| 节点接线图 | 工作流 class_type | 必填 / 可选 | 输出类型 |
|:---|:---|---:|:---|
| [H3 分段循环开始](#node-1) | `H3CompactStart` | 3 / 7 | `H3_COMPACT_FLOW` · `H3_COMPACT_STATE` · `INT` … |
| [H3 分段循环结束 / 合并](#node-2) | `H3CompactEnd` | 6 / 0 | `IMAGE` · `AUDIO` |
| [H3 双采样重叠约束](#node-3) | `H3CompactOverlap` | 6 / 0 | `CONDITIONING` · `LATENT` · `MODEL` |

<a name="node-1"></a>

### H3 分段循环开始

工作流标识 `H3CompactStart`　·　菜单 `MiniMax H3/Compact Loop`

```mermaid
flowchart LR
    N["H3 分段循环开始"]
    A["audio · AUDIO<br/>segment_frames · INT<br/>overlap_frames · INT"] -->|必填| N
    B["state · H3_COMPACT_STATE<br/>video0 · IMAGE<br/>video1 · IMAGE<br/>video2 · IMAGE<br/>另有 3 项"] -->|可选| N
    N -->|输出| Z["flow · H3_COMPACT_FLOW<br/>state · H3_COMPACT_STATE<br/>length · INT<br/>audio · AUDIO<br/>另有 6 项"]
    style N fill:#ede9fe,stroke:#8b5cf6,color:#4c1d95
    style A fill:#e0f2fe,stroke:#0284c7,color:#0c4a6e
    style B fill:#fef3c7,stroke:#d97706,color:#78350f
    style Z fill:#ccfbf1,stroke:#0d9488,color:#134e4a
```

| 方向 | 端口或参数 | 数据类型 | 说明或取值 |
|:---|:---|:---|:---|
| 必填 | `audio` | `AUDIO` | 音频 |
| 必填 | `segment_frames` | `INT` | 整数 |
| 必填 | `overlap_frames` | `INT` | 整数 |
| 可选 | `state` | `H3_COMPACT_STATE` | — |
| 可选 | `video0` | `IMAGE` | 图像批次 |
| 可选 | `video1` | `IMAGE` | 图像批次 |
| 可选 | `video2` | `IMAGE` | 图像批次 |
| 可选 | `video_audio0` | `AUDIO` | 音频 |
| 可选 | `video_audio1` | `AUDIO` | 音频 |
| 可选 | `video_audio2` | `AUDIO` | 音频 |
| 输出 1 | `flow` | `H3_COMPACT_FLOW` | — |
| 输出 2 | `state` | `H3_COMPACT_STATE` | — |
| 输出 3 | `length` | `INT` | 整数 |
| 输出 4 | `audio` | `AUDIO` | 音频 |
| 输出 5 | `video0` | `IMAGE` | 图像批次 |
| 输出 6 | `video1` | `IMAGE` | 图像批次 |
| 输出 7 | `video2` | `IMAGE` | 图像批次 |
| 输出 8 | `video_audio0` | `AUDIO` | 音频 |
| 输出 9 | `video_audio1` | `AUDIO` | 音频 |
| 输出 10 | `video_audio2` | `AUDIO` | 音频 |

<a name="node-2"></a>

### H3 分段循环结束 / 合并

工作流标识 `H3CompactEnd`　·　菜单 `MiniMax H3/Compact Loop`

```mermaid
flowchart LR
    N["H3 分段循环结束 / 合并"]
    A["flow · H3_COMPACT_FLOW<br/>state · H3_COMPACT_STATE<br/>low · LATENT<br/>high · LATENT<br/>另有 2 项"] -->|必填| N
    N -->|输出| Z["IMAGE<br/>AUDIO"]
    style N fill:#ede9fe,stroke:#8b5cf6,color:#4c1d95
    style A fill:#e0f2fe,stroke:#0284c7,color:#0c4a6e
    style Z fill:#ccfbf1,stroke:#0d9488,color:#134e4a
```

| 方向 | 端口或参数 | 数据类型 | 说明或取值 |
|:---|:---|:---|:---|
| 必填 | `flow` | `H3_COMPACT_FLOW` | — |
| 必填 | `state` | `H3_COMPACT_STATE` | — |
| 必填 | `low` | `LATENT` | 潜空间样本 |
| 必填 | `high` | `LATENT` | 潜空间样本 |
| 必填 | `images` | `IMAGE` | 图像批次 |
| 必填 | `original_audio` | `AUDIO` | 音频 |
| 输出 1 | `IMAGE` | `IMAGE` | 图像批次 |
| 输出 2 | `AUDIO` | `AUDIO` | 音频 |

<a name="node-3"></a>

### H3 双采样重叠约束

工作流标识 `H3CompactOverlap`　·　菜单 `MiniMax H3/Compact Loop`

```mermaid
flowchart LR
    N["H3 双采样重叠约束"]
    A["positive · CONDITIONING<br/>latent · LATENT<br/>state · H3_COMPACT_STATE<br/>stage · COMBO<br/>另有 2 项"] -->|必填| N
    N -->|输出| Z["positive · CONDITIONING<br/>latent · LATENT<br/>model · MODEL"]
    style N fill:#ede9fe,stroke:#8b5cf6,color:#4c1d95
    style A fill:#e0f2fe,stroke:#0284c7,color:#0c4a6e
    style Z fill:#ccfbf1,stroke:#0d9488,color:#134e4a
```

| 方向 | 端口或参数 | 数据类型 | 说明或取值 |
|:---|:---|:---|:---|
| 必填 | `positive` | `CONDITIONING` | 条件数据 |
| 必填 | `latent` | `LATENT` | 潜空间样本 |
| 必填 | `state` | `H3_COMPACT_STATE` | — |
| 必填 | `stage` | `COMBO` | 下拉选项 |
| 必填 | `model` | `MODEL` | 扩散模型 |
| 必填 | `sigmas` | `SIGMAS` | 噪声强度序列 |
| 输出 1 | `positive` | `CONDITIONING` | 条件数据 |
| 输出 2 | `latent` | `LATENT` | 潜空间样本 |
| 输出 3 | `model` | `MODEL` | 扩散模型 |

<a name="original"></a>

## 原版说明

<details>
<summary>展开查看原有文档、来源与版本说明</summary>

# h3-compact-loop-offline

Offline-ready, memory-guarded repackaging of [h3_compact_loop-](https://github.com/lufei-monkey/h3_compact_loop-.git) (`unknown`) for air-gapped ComfyUI deployments and memory-bounded containers.

## Offline & Stability Hardening

- **Preflight RAM/VRAM OOM protection (`_offline_memory.py`)**: Guards large (`>= 64 MiB`) tensor allocations, concatenations, upscales, and batch repeats inside ComfyUI node classes (`4` guarded call sites) via ComfyUI's `comfy.memory_management.check_cpu_allocation` (with cgroup v2/v1 fallback) and GPU free VRAM budget.
- **Zero startup/runtime pip installs**: Removed `install.py` / `requirements.txt` (`dependencies = []` in `pyproject.toml`) and neutralized `0` runtime pip call(s).
- **Offline-first model loading**: Enforced signature-safe `local_files_only=True` on `0` HuggingFace loader/download call(s) (overridable with `COMFYUI_OFFLINE_ALLOW_DOWNLOAD=1`).
- **CPU-only & headless safety**: Guarded `0` `torch.cuda.empty_cache()` call(s) and `0` top-level `PromptServer.instance` reference(s).
- **Local static assets**: all local / no remote runtime assets; stripped `0` remote `<img>` tag(s) from node descriptions.
- **Built-in offline fallbacks**: none required.


</details>

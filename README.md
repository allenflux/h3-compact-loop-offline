<h1 align="center"><img width="100%" src="docs-cn/art/header.svg" alt="H3 Compact Loop · 沿主音轨分段生成视频并衔接重叠帧"></h1>

<p align="center"><a href="#catalog"><img src="docs-cn/art/catalog.svg" alt="节点索引" width="144"></a>　<a href="#install"><img src="docs-cn/art/setup.svg" alt="安装指南" width="144"></a>　<a href="https://github.com/allenflux/comfyui-workflow-checks/blob/main/workflows/121-audio-window.json"><img src="docs-cn/art/example.svg" alt="示例工作流" width="144"></a></p>

按主音轨切分 MiniMax H3 长视频任务，在低、高两轮采样中分别传递上一段尾部的潜空间信息。通过重叠帧约束片段交界，最后收集各段结果。

## 使用示例

![载入完整主音轨 → 设置分段与重叠帧数 → 双阶段采样衔接前段 → 汇总各段生成结果](docs-cn/art/workflow.svg)

<a name="install"></a>

## 安装与定位

接口参考版本 **1.0.4**　·　**3** 个节点　·　部署基线 **Linux x86_64 / Python 3.12 / ComfyUI 0.48.1**

配置好对应的 Registry 后，执行以下命令。`--no-deps` 会跳过依赖安装，运行时使用镜像和包内提供的依赖。

```bash
comfy node install h3-compact-loop-offline@1.0.4 --mode local --no-deps --exit-on-fail
```

重启 ComfyUI 后，在画布上双击并搜索 **H3 分段循环开始**。导入 API 工作流时，用下表中的 `class_type` 核对节点标识。

<a name="catalog"></a>

## 节点索引

点击节点名查看接线图。实线表示必填输入或输出，虚线表示可选输入。`COMBO` 表示下拉选择。端口较多时，图中每组展示前四项，完整顺序见图下方的表格。

| 节点接线图 | 工作流 class_type | 必填 / 可选 | 输出类型 |
|:---|:---|---:|:---|
| [H3 分段循环开始](#node-1) | `H3CompactStart` | 3 / 7 | `H3_COMPACT_FLOW` · `H3_COMPACT_STATE` · `INT` … |
| [H3 分段循环结束 / 合并](#node-2) | `H3CompactEnd` | 6 / 0 | `IMAGE` · `AUDIO` |
| [H3 双采样重叠约束](#node-3) | `H3CompactOverlap` | 6 / 0 | `CONDITIONING` · `LATENT` · `MODEL` |

<a name="node-1"></a>

### H3 分段循环开始

工作流标识 `H3CompactStart`　·　菜单 `MiniMax H3/Compact Loop`

![H3 分段循环开始 · 接线图](docs-cn/art/node-001.svg)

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

![H3 分段循环结束 / 合并 · 接线图](docs-cn/art/node-002.svg)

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

![H3 双采样重叠约束 · 接线图](docs-cn/art/node-003.svg)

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

## 参考资料

[打包说明](PACKAGING.md)　 / 　[许可协议](LICENSE)　 / 　[原版说明](#original)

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

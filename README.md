# H3 Compact Loop

简体中文 · [English](README.en.md)

## 简介

按主音轨切分 MiniMax H3 长视频任务，在低、高两轮采样中分别传递上一段尾部的潜空间信息。

**主要功能**

- 用 `segment_frames` 和 `overlap_frames` 调节分段长度与重叠帧数
- 分别处理低分辨率与高分辨率阶段的潜变量
- 输出视频可保留原片音轨

<a name="catalog"></a>

[查看全部 3 个节点及接线图](#ports)

## 示例

<details>
<summary>按主音轨分段生成长视频</summary>

按完整音轨切分视频任务，设置每段长度和重叠帧数。两轮采样分别沿用上一段尾部的潜变量，让相邻片段在同一位置衔接，再汇总画面和音轨。

相关节点　[H3 分段循环开始](#node-1) · [H3 双采样重叠约束](#node-3) · [H3 分段循环结束 / 合并](#node-2)

![按主音轨分段生成长视频](docs-cn/art/workflow.svg)

![H3 分段循环开始 接线图](docs-cn/art/node-001.svg)

</details>

<details>
<summary>设置音频分段窗口</summary>

用 `1` 秒、`16 kHz` 的单声道静音测试分段，相邻片段重叠 `5` 帧。

示例节点　[H3 分段循环开始](#node-1)

![设置音频分段窗口](docs-cn/art/node-001.svg)

</details>

## ComfyUI 工作流

[设置音频分段窗口 · API JSON](https://github.com/allenflux/comfyui-workflow-checks/blob/main/workflows/121-audio-window.json)

预览文本应包含 `22`。

<a name="install"></a>

## 安装

先安装 [ComfyUI](https://github.com/Comfy-Org/ComfyUI) 和 `comfy-cli`，将 CLI 指向提供此版本的 Registry。

```bash
comfy node install h3-compact-loop-offline@1.0.4 --mode local --no-deps --exit-on-fail
```

`--no-deps` 会跳过依赖安装，运行时使用镜像和包中已有的依赖。重启 ComfyUI 后，双击画布搜索 `H3 分段循环开始`。

参考环境为 Linux x86_64、Python 3.12 和 ComfyUI 0.48.1。

<a name="ports"></a>

## 参数与接线图

<a name="node-1"></a>

<details>
<summary>H3 分段循环开始</summary>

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

</details>

<a name="node-2"></a>

<details>
<summary>H3 分段循环结束 / 合并</summary>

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

</details>

<a name="node-3"></a>

<details>
<summary>H3 双采样重叠约束</summary>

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

</details>

---

[打包说明](PACKAGING.md) · [许可协议](LICENSE)

<a name="original"></a>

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

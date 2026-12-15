# H3 Compact Loop

[简体中文](README.md) · English

## About

Split long MiniMax H3 generations along a master audio track and carry overlapping latent frames between segments across both sampling passes.

**Features**

- Segment length and overlap in frames
- Separate latents for low- and high-resolution passes
- Optional retention of the original soundtrack

<a name="catalog"></a>

[Browse all 3 nodes and wiring diagrams](#ports)

## Examples

<details>
<summary>Generate video segments along a master track</summary>

1. Load the master audio track.
2. Set segment length and frame overlap.
3. Carry overlap through both sampling passes.
4. Collect the generated segments.

Nodes · [H3 分段循环开始](#node-1) · [H3 双采样重叠约束](#node-3) · [H3 分段循环结束 / 合并](#node-2)

![Generate video segments along a master track (Chinese diagram)](docs-cn/art/workflow.svg)

![H3 分段循环开始 wiring diagram](docs-cn/art/node-001.svg)

</details>

<details>
<summary>Set the audio window</summary>

A one-second silent mono track at `16 kHz` tests the window length with an overlap of `5` frames.

Example node · [H3 分段循环开始](#node-1)

![Set the audio window](docs-cn/art/node-001.svg)

</details>

## ComfyUI workflow

[Set the audio window · API JSON](https://github.com/allenflux/comfyui-workflow-checks/blob/main/workflows/121-audio-window.json)

The preview should contain `22`.

<a name="install"></a>

## Installation

Install [ComfyUI](https://github.com/Comfy-Org/ComfyUI) and `comfy-cli`, then configure the CLI to use the registry that hosts this version.

```bash
comfy node install h3-compact-loop-offline@1.0.4 --mode local --no-deps --exit-on-fail
```

`--no-deps` skips dependency installation. The package uses the libraries in the image and the bundle. Restart ComfyUI, double-click the canvas and search for `H3 分段循环开始`.

Reference environment · Linux x86_64 · Python 3.12 · ComfyUI 0.48.1

<a name="ports"></a>

## Parameters and wiring

<a name="node-1"></a>

<details>
<summary>H3 分段循环开始</summary>

Workflow ID `H3CompactStart` · Menu `MiniMax H3/Compact Loop`

![H3 分段循环开始 · wiring diagram](docs-cn/art/node-001.svg)

| Direction | Port or parameter | Type | Values or description |
|:---|:---|:---|:---|
| Required | `audio` | `AUDIO` | Audio |
| Required | `segment_frames` | `INT` | Integer |
| Required | `overlap_frames` | `INT` | Integer |
| Optional | `state` | `H3_COMPACT_STATE` | — |
| Optional | `video0` | `IMAGE` | Image batch |
| Optional | `video1` | `IMAGE` | Image batch |
| Optional | `video2` | `IMAGE` | Image batch |
| Optional | `video_audio0` | `AUDIO` | Audio |
| Optional | `video_audio1` | `AUDIO` | Audio |
| Optional | `video_audio2` | `AUDIO` | Audio |
| Output 1 | `flow` | `H3_COMPACT_FLOW` | — |
| Output 2 | `state` | `H3_COMPACT_STATE` | — |
| Output 3 | `length` | `INT` | Integer |
| Output 4 | `audio` | `AUDIO` | Audio |
| Output 5 | `video0` | `IMAGE` | Image batch |
| Output 6 | `video1` | `IMAGE` | Image batch |
| Output 7 | `video2` | `IMAGE` | Image batch |
| Output 8 | `video_audio0` | `AUDIO` | Audio |
| Output 9 | `video_audio1` | `AUDIO` | Audio |
| Output 10 | `video_audio2` | `AUDIO` | Audio |

</details>

<a name="node-2"></a>

<details>
<summary>H3 分段循环结束 / 合并</summary>

Workflow ID `H3CompactEnd` · Menu `MiniMax H3/Compact Loop`

![H3 分段循环结束 / 合并 · wiring diagram](docs-cn/art/node-002.svg)

| Direction | Port or parameter | Type | Values or description |
|:---|:---|:---|:---|
| Required | `flow` | `H3_COMPACT_FLOW` | — |
| Required | `state` | `H3_COMPACT_STATE` | — |
| Required | `low` | `LATENT` | Latent samples |
| Required | `high` | `LATENT` | Latent samples |
| Required | `images` | `IMAGE` | Image batch |
| Required | `original_audio` | `AUDIO` | Audio |
| Output 1 | `IMAGE` | `IMAGE` | Image batch |
| Output 2 | `AUDIO` | `AUDIO` | Audio |

</details>

<a name="node-3"></a>

<details>
<summary>H3 双采样重叠约束</summary>

Workflow ID `H3CompactOverlap` · Menu `MiniMax H3/Compact Loop`

![H3 双采样重叠约束 · wiring diagram](docs-cn/art/node-003.svg)

| Direction | Port or parameter | Type | Values or description |
|:---|:---|:---|:---|
| Required | `positive` | `CONDITIONING` | Conditioning |
| Required | `latent` | `LATENT` | Latent samples |
| Required | `state` | `H3_COMPACT_STATE` | — |
| Required | `stage` | `COMBO` | Dropdown |
| Required | `model` | `MODEL` | Diffusion model |
| Required | `sigmas` | `SIGMAS` | Sigma schedule |
| Output 1 | `positive` | `CONDITIONING` | Conditioning |
| Output 2 | `latent` | `LATENT` | Latent samples |
| Output 3 | `model` | `MODEL` | Diffusion model |

</details>

---

[Packaging](PACKAGING.md) · [License](LICENSE) · [Original documentation](README.md#original)

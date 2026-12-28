"""Run with ComfyUI on PYTHONPATH and the original 121-audio-window.json as argument."""
import asyncio
import importlib.util
import json
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import torch
from comfy.cli_args import args

args.cpu = True
import nodes
import execution
from comfy.nested_tensor import NestedTensor
from comfy_execution.graph import DynamicPrompt
from comfy_extras.nodes_audio import EmptyAudio
from comfy_extras.nodes_minimax_h3 import temporal_shape
from comfy_extras.nodes_preview_any import PreviewAny

spec = importlib.util.spec_from_file_location("loop_core_test", Path(__file__).resolve().parents[1] / "__init__.py")
loop = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = loop
spec.loader.exec_module(loop)


class Model:
    """Minimal model hooks for the real H3 overlap and drift logic."""
    def __init__(self):
        self.model = SimpleNamespace(model_type=SimpleNamespace(name="FLOW_AV"))
        self.model_options = {}

    def clone(self):
        return Model()

    def set_model_denoise_mask_function(self, fn):
        self.model_options["denoise_mask_function"] = fn

    def add_wrapper_with_key(self, *args):
        pass


class CoreChecks(unittest.TestCase):
    def test_original_audio_window_in_queue(self):
        prompt = json.loads(fixture.read_text(encoding="utf-8"))
        self.assertNotIn("duration_mode", prompt["2"]["inputs"])
        self.assertNotIn("total_duration", prompt["2"]["inputs"])
        with patch.dict(nodes.NODE_CLASS_MAPPINGS, {
            **loop.NODE_CLASS_MAPPINGS, "EmptyAudio": EmptyAudio, "PreviewAny": PreviewAny,
        }):
            valid, error, outputs, errors = asyncio.run(execution.validate_prompt("test", prompt, None))
        self.assertTrue(valid, (error, errors))
        self.assertIn("3", outputs)
        self.assertFalse(errors)

    def render(self, total, make_audio, segment=56, overlap=22):
        graph = DynamicPrompt({
            "1": {"class_type": "H3CompactStart", "inputs": {}},
            "2": {"class_type": "H3CompactEnd", "inputs": {"flow": ["1", 0]}},
        })
        state = None
        for start, length in loop.layout(total, segment, overlap):
            out = loop.H3CompactStart().run("manual", total / 24, segment, overlap, state=state)
            latent, waveform = make_audio(out[1], round(start * 32000 / 24))
            audio = {"sample_rate": 32000, "waveform": waveform}
            result = loop.H3CompactEnd().run(
                ["1", 0], out[1], latent, latent, torch.zeros(length, 1, 1, 3),
                decoded_audio=audio, dynprompt=graph, unique_id="2",
            )
            if isinstance(result, tuple):
                self.assertEqual(len(result[0]), total)
                return result[1]["waveform"]
            state = next(node["inputs"]["state"] for node in result["expand"].values()
                         if node["class_type"] == "H3CompactStart")
        self.fail("missing final output")

    def test_93_latents_no_silence_at_seam(self):
        wave = self.render(90, lambda state, start: ({"samples": torch.zeros(1)}, torch.ones(1, 1, 93 * 800)))
        self.assertEqual(wave.shape[-1], 120000)
        self.assertTrue(torch.all(wave[..., 74399:74668] == 1))
        self.assertTrue(torch.all(wave[..., :-267] == 1))
        self.assertEqual(torch.count_nonzero(wave[..., -267:]), 0)

    def test_absolute_position_across_three_windows(self):
        def ramp(state, start):
            length = 74400 if state["index"] < 2 else 75000
            return {"samples": torch.zeros(1)}, torch.arange(start, start + length, dtype=torch.float32)[None, None, :]
        wave = self.render(124, ramp)
        expected = torch.arange(round(124 * 32000 / 24), dtype=torch.float32)
        torch.testing.assert_close(wave.flatten(), expected, rtol=0, atol=0)

    def test_locked_audio_never_replays_at_a_seam(self):
        def decode_markers(state, start):
            # A copied latent carries its old timestamp, unlike a waveform
            # generated independently of the overlap node.
            _, video_t, audio_t = temporal_shape(state["length"])
            video = torch.zeros(1, 24, video_t, 1, 1)
            stamps = start + torch.arange(audio_t, dtype=torch.float32) * 800
            audio = stamps.reshape(1, 1, 1, -1).repeat(1, 32, 2, 1)
            _, latent, _ = loop.H3CompactOverlap().apply(
                [], {"samples": NestedTensor((video, audio))}, state,
                "high", Model(), torch.tensor([1., 0.]),
            )
            markers = latent["samples"].tensors[1][:, 0, :, :, None]
            return latent, (markers + torch.arange(800)).flatten(-2)

        for segment, overlap in ((124, 22), (56, 22), (39, 22), (22, 5)):
            with self.subTest(segment=segment, overlap=overlap):
                # Four windows exercise all three phases of the 24/40 Hz grids.
                last_start = 3 * (segment - overlap)
                total = last_start + segment
                wave = self.render(total, decode_markers, segment, overlap)
                end = round(total * 32000 / 24)
                decoded_end = round(last_start * 32000 / 24) + temporal_shape(segment)[2] * 800
                expected = torch.arange(end, dtype=torch.float32)
                expected[decoded_end:] = 0
                torch.testing.assert_close(wave, expected.expand(1, 2, -1), rtol=0, atol=0)


if __name__ == "__main__":
    fixture = Path(sys.argv.pop(1))
    unittest.main()

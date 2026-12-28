"""Run with ComfyUI on PYTHONPATH and the original 121-audio-window.json as argument."""
import asyncio
import importlib.util
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

import torch
from comfy.cli_args import args

args.cpu = True
import nodes
import execution
from comfy_execution.graph import DynamicPrompt
from comfy_extras.nodes_audio import EmptyAudio
from comfy_extras.nodes_preview_any import PreviewAny

spec = importlib.util.spec_from_file_location("loop_core_test", Path(__file__).resolve().parents[1] / "__init__.py")
loop = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = loop
spec.loader.exec_module(loop)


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

    def render(self, total, make_audio):
        graph = DynamicPrompt({
            "1": {"class_type": "H3CompactStart", "inputs": {}},
            "2": {"class_type": "H3CompactEnd", "inputs": {"flow": ["1", 0]}},
        })
        state = None
        latent = {"samples": torch.zeros(1)}
        for index, (start, length) in enumerate(loop.layout(total, 56, 22)):
            out = loop.H3CompactStart().run("manual", total / 24, 56, 22, state=state)
            audio = {"sample_rate": 32000, "waveform": make_audio(index, round(start * 32000 / 24))}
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
        wave = self.render(90, lambda i, start: torch.ones(1, 1, 93 * 800))
        self.assertEqual(wave.shape[-1], 120000)
        self.assertTrue(torch.all(wave[..., 74399:74668] == 1))
        self.assertTrue(torch.all(wave[..., :-267] == 1))
        self.assertEqual(torch.count_nonzero(wave[..., -267:]), 0)

    def test_absolute_position_across_three_windows(self):
        def ramp(index, start):
            length = 74400 if index < 2 else 75000
            return torch.arange(start, start + length, dtype=torch.float32)[None, None, :]
        wave = self.render(124, ramp)
        expected = torch.arange(round(124 * 32000 / 24), dtype=torch.float32)
        torch.testing.assert_close(wave.flatten(), expected, rtol=0, atol=0)


if __name__ == "__main__":
    fixture = Path(sys.argv.pop(1))
    unittest.main()

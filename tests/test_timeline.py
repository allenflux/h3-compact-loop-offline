"""Synthetic CPU timelines with no model dependencies."""
import importlib.util
from pathlib import Path
import sys
import types
import unittest
from unittest.mock import patch

import torch


class Timeline(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = Path(__file__).resolve().parents[1]
        spec = importlib.util.spec_from_file_location("loop_test", root / "__init__.py",
                                                     submodule_search_locations=[str(root)])
        cls.pkg = importlib.util.module_from_spec(spec)
        with patch.dict(sys.modules, {"loop_test": cls.pkg}):
            spec.loader.exec_module(cls.pkg)

    def end(self, state, images, **inputs):
        graph = types.SimpleNamespace(GraphBuilder=None, is_link=None)
        with patch.dict(sys.modules, {"comfy_execution.graph_utils": graph}):
            return self.pkg.H3CompactEnd().run("loop", state, {}, {}, images, **inputs)

    def test_manual_references_and_final_slot(self):
        image = torch.ones(1, 2, 2, 3)
        audio = {"waveform": torch.ones(1, 1, 240), "sample_rate": 240}
        out = self.pkg.H3CompactStart().run(
            "manual", 1, 124, 22, image8=image, Audio2=audio, video0=image, video_audio_0=audio,
        )
        self.assertEqual(len(out), 27)
        self.assertIs(out[18], image)
        self.assertIs(out[21], audio)
        self.assertIs(out[7], out[22])
        self.assertEqual(out[25:], (1.0, 0))
        self.assertEqual(len(out[4]), out[2])
        frames, sound = self.end(out[1], out[4], decoded_audio=audio)
        self.assertEqual(len(frames), 24)
        self.assertTrue(torch.equal(sound["waveform"], audio["waveform"]))

    def test_audio_duration_and_original_audio(self):
        audio = {"waveform": torch.ones(1, 1, 120), "sample_rate": 240}
        out = self.pkg.H3CompactStart().run(audio=audio, segment_frames=124, overlap_frames=22)
        frames, sound = self.end(out[1], torch.rand(out[2], 1, 1, 3), original_audio=audio)
        self.assertEqual(len(frames), 12)
        self.assertEqual(sound["waveform"].shape[-1], 120)

    def test_second_segment_trims_the_overlap_once(self):
        start = self.pkg.H3CompactStart()
        first = start.run("manual", 1.5, 22, 5)
        state = dict(first[1], index=1, frames=[torch.zeros(22, 1, 1, 3)],
                     generated_audio_enabled=True,
                     generated_audio_chunks=[{"waveform": torch.zeros(1, 1, 220), "sample_rate": 240}])
        out = start.run("manual", 1.5, 22, 5, state=state)
        self.assertEqual(out[-1], 1)
        audio = {"waveform": torch.ones(1, 1, out[2] * 10), "sample_rate": 240}
        frames, sound = self.end(out[1], torch.ones(out[2], 1, 1, 3), decoded_audio=audio)
        self.assertEqual(len(frames), 36)
        self.assertEqual(sound["waveform"].shape[-1], 360)
        self.assertEqual(sound["waveform"].sum().item(), 140)

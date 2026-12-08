import tempfile
import unittest
import wave
from array import array
from pathlib import Path

import dsa


class RendererHelpersTest(unittest.TestCase):
    def test_velocity_labels(self):
        self.assertEqual([dsa.velocity_name(v) for v in (40, 80, 120)], ["Soft", "Mid", "Hard"])

    def test_safe_names_and_gm_mapping(self):
        self.assertEqual(dsa.safe_name("Crash Cymbal 1"), "Crash_Cymbal_1")
        self.assertEqual(dsa.GM_DRUMS[36], ("Kick", "Bass_Drum_1"))
        self.assertEqual(dsa.GM_DRUMS[42][0], "HiHat")

    def test_24_bit_stereo_wav_roundtrip_header(self):
        left = array("f", [0.0, 0.5, -0.5, 1.0])
        right = array("f", [0.25, -0.25, 0.75, -1.0])
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "sample.wav"
            dsa.write_wav(path, left, right, 44100, 24)
            with wave.open(str(path), "rb") as f:
                self.assertEqual(f.getnchannels(), 2)
                self.assertEqual(f.getframerate(), 44100)
                self.assertEqual(f.getsampwidth(), 3)
                self.assertEqual(f.getnframes(), 4)
                self.assertEqual(f.readframes(4), dsa.wav_bytes(left, right, 24))

    def test_16_and_32_bit_frame_sizes(self):
        samples = array("f", [0.0, 0.1])
        self.assertEqual(len(dsa.wav_bytes(samples, samples, 16)), 8)
        self.assertEqual(len(dsa.wav_bytes(samples, samples, 32)), 16)


if __name__ == "__main__":
    unittest.main()

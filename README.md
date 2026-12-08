# DSA — Drum Samples Acquisition

DSA is a small Linux-first workflow for assessing SoundFont percussion and rendering individual MIDI notes to WAV. It is independent of SimpleDAW and has no SimpleDAW dependency.

## Status

The DSA-02 converter is implemented and smoke-tested. DSA-01 source/license assessment remains incomplete because exact binaries and redistribution terms have not been verified for the target versions. DSA-03's redistributable prototype is therefore blocked: **no WAV library is included or released**. DSA-04/05 bulk work has not started.

Read [project status](STATUS.md), [SoundFont assessment](docs/SOUNDFONT_ASSESSMENT.md), and [licensing gate](docs/LICENSING.md).

## Requirements

- Linux, Python 3.10+
- FluidSynth shared library (`sudo apt install libfluidsynth3` on Debian/Ubuntu)
- Optional FluidSynth command line (`sudo apt install fluidsynth`)

The Python utility uses only the standard library and `ctypes`; no PyPI runtime package is required.

## Quick start

```sh
python3 dsa.py inspect --sf2 /path/to/source.sf2
python3 dsa.py render --sf2 /path/to/source.sf2 --bank 128 --program 0 \
  --notes 36,38,42 --velocities 40,80,120 --out DrumSamples
```

For practical automatic note detection, use `--auto-notes` to probe GM percussion notes 35–81. This only identifies notes that produce audio; verify their meaning and mappings by listening. See [usage](docs/USAGE.md).

Defaults are 44.1 kHz, 24-bit PCM, stereo, no reverb/chorus, and velocities 40/80/120. They are provisional and require owner audition/approval. Samples are not peak-normalized.

## Source and output policy

Keep source `.sf2`/`.sf3` files and generated `.wav` libraries out of Git. Review the exact source terms before distributing isolated rendered samples. No prototype or release ZIP is included until redistribution rights are established.

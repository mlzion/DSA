# DSA — Drum Samples Acquisition

DSA is a Linux-first toolkit for inspecting, curating, and rendering SoundFont resources. It is independent of SimpleDAW and has no SimpleDAW dependency.

## Status

The DSA-02 WAV renderer is retained. DSA-04 adds a reusable SF2 family splitter and verified FluidR3 GM 3.1 catalogs. Read [curated catalog verification](docs/FLUIDR3_CURATED.md) and [project status](STATUS.md). MuseScore General HQ 0.2.1 has a documented manual MIT license review; the DSA-05 workflow pins source version 0.2.1-1, verifies checksums, preserves all notices, and builds the catalogs. See [DSA-05 status](docs/MUSESCOREHQ_CURATED.md). GeneralUser GS remains deferred.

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
python3 sf2_split.py /path/to/FluidR3_GM.sf2 --out-dir catalogs --source-name FluidR3
```

For practical automatic note detection, use `--auto-notes` to probe GM percussion notes 35–81. This only identifies notes that produce audio; verify their meaning and mappings by listening. See [usage](docs/USAGE.md).

Defaults are 44.1 kHz, 24-bit PCM, stereo, no reverb/chorus, and velocities 40/80/120. They are provisional and require owner audition/approval. Samples are not peak-normalized.

## Source and output policy

Keep source `.sf2`/`.sf3` files, derived catalog binaries, and generated `.wav` libraries out of Git. Preserve the source library's required notices in any redistribution package. FluidR3 source version, checksums, catalog inventory, and verification are documented in [docs/FLUIDR3_CURATED.md](docs/FLUIDR3_CURATED.md).

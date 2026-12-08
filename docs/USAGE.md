# Conversion utility usage

## Split an SF2 by General MIDI family

`sf2_split.py` creates one self-contained SF2 per nonempty General MIDI program family. It preserves descriptive preset names, sample PCM, local/global zones, generators, and modulators while rebuilding bank/program addresses and pruning unreferenced instruments and samples. Melodic/effect presets are placed in bank 0 with sequential program numbers within their catalog. Bank-128 percussion kits retain their bank and original program assignments.

```sh
python3 sf2_split.py /path/to/source.sf2 --out-dir catalogs --source-name FluidR3
```

The output includes a `mapping-manifest.json` with source/output hashes, original and new addresses, per-catalog byte and preset/instrument/sample counts, and sample overlap. It does not alter the input file. Keep each catalog from its source library separate. The utility follows the standard GM 0–127 family ranges; verify source-specific preset naming and licensing before redistribution. See [FluidR3 curated catalog verification](FLUIDR3_CURATED.md) for the audited source, full inventory, checksums, verification procedure, and benchmark results.

## Install

Debian/Ubuntu:

```sh
sudo apt update
sudo apt install python3 libfluidsynth3 fluidsynth
```

Python runtime needs no third-party package. `libfluidsynth3` is used through `ctypes`; the `fluidsynth` executable is optional and useful for manual inspection. The code has been developed against FluidSynth 2.x API symbols and should be checked against the distribution's library version.

## Inspect presets

```sh
python3 dsa.py inspect --sf2 /absolute/path/to/source.sf2 > presets.json
```

This enumerates preset bank, program, and name, and marks bank 128 as the common percussion-bank convention. SoundFonts can use other banks; inspect every listed preset and test the intended bank/program before rendering.

## Render an explicit note list

```sh
python3 dsa.py render \
  --sf2 /absolute/path/to/source.sf2 \
  --source-name GeneralUser_GS_1.442 \
  --kit Standard \
  --bank 128 --program 0 \
  --notes 35,36,38,42,46,49,51 \
  --instrument-names 35:Kick_Acoustic_Bass_Drum,36:Kick_Bass_Drum_1,38:Snare_Acoustic_Snare,42:HiHat_Closed_Hi_Hat,46:HiHat_Open_Hi_Hat,49:Crash_Crash_Cymbal_1,51:Ride_Ride_Cymbal_1 \
  --velocities 40,80,120 \
  --rate 44100 --bit-depth 24 --out DrumSamples
```

The output tree is `DrumSamples/<source>/<kit>/`, with a `manifest.json` in each rendered kit folder. If `--instrument-names` is omitted, the utility uses the GM Level 1 drum map for notes 35–81 and labels out-of-map notes `Percussion_Note_NNN`.

## Automatic note probing

```sh
python3 dsa.py render --sf2 source.sf2 --bank 128 --program 0 --auto-notes --out DrumSamples
```

This checks GM percussion note numbers 35–81 at velocity 80 and renders notes that produce non-silent audio. `--scan-all-notes` probes all 128 MIDI notes. This is a practical audio-presence check, not semantic instrument recognition. Verify the resulting mappings by audition and source documentation; the GM map is only a naming convention.

## Rendering behavior and caveats

- Offline deterministic FluidSynth rendering with chorus and reverb disabled.
- Defaults: 44.1 kHz, stereo, 24-bit PCM WAV, velocity 40/80/120, synth gain 0.2, 100 ms note hold, up to 8 s of decay capture.
- `--note-hold` and `--max-tail` control hold and tail durations. After note-off, a tail is stopped when no samples exceed `--silence-db` for 250 ms, or at the configured maximum. The stored file is trimmed to the last above-threshold point plus a 50 ms guard, preserving natural decays while avoiding the fixed minimum durations that earlier caused same-length outputs. A `tail_limit_reached` diagnostic calls out max-tail truncation risk.
- Samples are not peak-normalized. FluidSynth gain is consistent across all renders, so layer and instrument dynamics remain relative within the render set.
- The 24-bit writer clamps out-of-range floating point values and reports the pre-clamp peak. Any `clipped: true` row needs review; do not treat clamp as a repair strategy.
- Output is stereo, retaining FluidSynth's preset panning. It does not preserve mono file layout because the SF2 may pan samples through the synthesis engine.
- Exclusive-class behavior is not modeled between different notes in one simultaneous performance. Each file is rendered with the percussion channel silenced first, which isolates note output. It cannot emulate choke interactions; pairwise choke testing would require sequenced multi-note renders.
- Reproducibility depends on using the same SF2 bytes, FluidSynth build, settings, platform and arguments. Source SHA-256, FluidSynth version, settings, and output SHA-256 values are recorded. No per-layer normalization or synthetic velocity timbral changes are added.
- An exact file hash flags exact duplicates only. Similarity across separate files/kits is a review task and is not yet automatically scored.

## Manifest

`manifest.json` records source hash, bank/program/kit/note/velocity, WAV format, duration, peak, RMS, silence/clipping/tail flags, and WAV SHA-256. Failed samples receive an error row and make the CLI return nonzero. Review every failure and every warning before accepting a library.

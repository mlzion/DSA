# DSA-03 private prototype verification

Verification performed 2026-12-08 for private owner evaluation. No WAV files or ZIP are included in GitHub. The complete WAV library, manifest, inventory, source license notice and reproducibility instructions are in the private local ZIP delivered separately.

## Source and render settings

- Source: original FluidR3 GM, package 3.1 from `https://cdn-fastly.deb.debian.org/debian/pool/main/f/fluid-soundfont/fluid-soundfont_3.1.orig.tar.gz`.
- Source archive SHA-256: `2621acaa1c78e4abdb24bdd163230cc577e61276936d6aa6e3180582142f0343`.
- SF2 SHA-256: `74594e8f4250680adf590507a306655a299935343583256f3b722c48a1bc1cb0`.
- Included source license: MIT, Frank Wen, copyright notice preserved in the private ZIP.
- FluidSynth 2.4.4, bank 128/program 0 (`Standard`), MIDI notes 35–81 inclusive, velocities 40/80/120.
- 44.1 kHz, stereo, 24-bit PCM, reverb/chorus disabled, single shared synth gain 0.8, 100 ms note hold, maximum 8 s tail, silence threshold −72 dBFS.
- Tail detection waits for 250 ms below threshold and stores the audio through 50 ms after the last above-threshold sample. No sample reached the 8 s limit.

## Inventory and automated verification

- 47 standard GM drum MIDI notes × 3 velocity layers = **141 WAV files**.
- All files opened as 44.1 kHz, stereo, 24-bit PCM; filenames and MIDI note mappings matched the GM Level 1 percussion map. No failed, silent, or clipped files were flagged.
- Peak range: 0.01552–0.52295 (maximum −5.63 dBFS); RMS range: 0.000874–0.08951. No per-file or per-layer normalization was applied.
- At one shared synth gain, RMS increased Soft < Mid < Hard for all 47 notes. Median RMS ratios were 4.03× Mid/Soft and 2.24× Hard/Mid.
- Velocity timbre: maximum normalized cross-correlation after time alignment, over adjacent layers and the first 300 ms, had a median of 0.9999993 and minimum of 0.9653. This source's three layers are primarily loudness differences, not distinct timbral recordings. DSA did not manufacture timbral variation.
- Duration range: 0.136–4.992 seconds; 140 unique frame counts across 141 samples. One duration occurs twice (note 54 at Mid and note 61 at Hard); there are no exact duplicate WAV hashes. Cymbal/ringing tails are substantially longer than kick/snare decays.
- Stereo: 125/141 files have non-identical L/R channels; the other files are centered/mono content in a stereo WAV.
- Uncompressed WAV data: 32,088,420 bytes. ZIP size and SHA-256 are provided in the private delivery report and archive sidecar.
- Repeated render of notes 36, 38, and 42 at all three velocities using identical source, settings and FluidSynth version produced matching WAV SHA-256 values and durations.
- `python3 -m unittest discover -v`: 4 tests passed. `python3 -m py_compile dsa.py`: passed.

## Output-level finding

The earlier low peaks were primarily caused by FluidSynth's `synth.gain=0.2` setting. For note 80 velocities, the earlier probe's highest peak was 0.0584 (−24.7 dBFS); raising the one shared gain from 0.2 to 0.8 raises that peak by 4× to 0.2336 (−12.6 dBFS). Across the complete three-layer kit, the highest peak is 0.52295 (−5.63 dBFS), leaving headroom and avoiding clipping. Gain is shared across the entire library, preserving relative levels. The reusable utility retains its conservative 0.2 default; the exact prototype command explicitly uses 0.8.

## Limitations

- The MIDI note list uses the standard GM Level 1 mapping. FluidR3 also produces audio on some non-standard keys outside 35–81; those keys are outside the Standard GM kit inventory and were excluded.
- Samples are rendered one at a time with the percussion channel cleared between notes. Simultaneous exclusive-class/choke interactions (for example closed/open hi-hat choking) are not represented in individual sample files.
- File metrics and mapping were verified automatically. No subjective listening/audition was performed; owner audition is still needed before accepting these provisional settings.
- The private ZIP is not a public GitHub release. GeneralUser GS and MuseScore General HQ remain unassessed at the exact-binary/terms level.

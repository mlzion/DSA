# Verification report

Run date: 2026-12-08. This verifies the converter implementation only. It is **not** a DSA-03 prototype verification: the test SoundFont is a system-installed TimGM asset, not one of the three requested sources, and generated test WAVs stayed under `/tmp`.

## Automated checks

- `python3 -m unittest discover -v`: 4 tests passed (24-bit stereo WAV header/data, 16/32-bit frame sizes, velocity labels, naming/GM mapping).
- `python3 -m py_compile dsa.py`: passed.
- `python3 dsa.py --help`: passed.
- FluidSynth preset enumeration against `/usr/share/sounds/sf2/TimGM6mb.sf2`: 136 presets listed, including 8 bank-128 percussion kits.
- Automatic note probe, bank 128/program 0: detected MIDI notes 35–81 (47 notes) and wrote 47 readable stereo WAVs at 44.1 kHz/24-bit. Each had no silent, clipped, or failed manifest flag. Test output size: 9,074,776 bytes.
- Rendering notes 36, 38, 42 at velocities 40/80/120: 9 WAVs readable; each note's peak and RMS rose across the three velocities; all nine hashes differed. In this test SF, changes were consistent with amplitude scaling; no artificial timbral layers were introduced.
- Repeat render of note 36 at velocity 80 with identical args: WAV SHA-256 matched exactly (`fea045b72aa610661cdc51adcceec924562b601133df21f762adba0e03794bf4`).

The TimGM test SoundFont is Debian package `timgm6mb-soundfont`, SHA-256 `c5378b62028c920cb11e4803327983fee2f2cdff5dc89c708e39da417e51c854`; Debian records it under GPL-2. It was used only as a local renderer test fixture and is not included in Git or distributed by DSA.

## Prototype verification state

No requested kit, target WAV, prototype manifest, ZIP, or ZIP SHA-256 exists. No verified source kit can yet be selected because exact versions and isolated-sample redistribution permissions remain unresolved. Consequently, target kit mapping, natural decay, clipping, silence, actual velocity-zone differences, and kit duplicate checks remain unverified.

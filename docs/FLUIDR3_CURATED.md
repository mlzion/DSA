# FluidR3 GM curated catalogs

**Owner acceptance:** The owner accepted the FluidR3 family catalogs in SimpleDAW (recorded for DSA-05 authorization). The source identity, license, catalog inventory, and verification details follow.

Generated with `sf2_split.py` from the original FluidR3 GM 3.1 SoundFont. The splitter copies referenced SF2 zones and sample ranges, remaps table indices, removes unreferenced instruments and samples, and leaves PCM values unchanged. It does not resample, normalize, or combine sources.

## Reproduce

```sh
curl -fL 'https://cdn-fastly.deb.debian.org/debian/pool/main/f/fluid-soundfont/fluid-soundfont_3.1.orig.tar.gz' -o fluid-soundfont_3.1.orig.tar.gz
sha256sum fluid-soundfont_3.1.orig.tar.gz
tar -xzf fluid-soundfont_3.1.orig.tar.gz
python3 sf2_split.py fluid-soundfont-3.1/FluidR3_GM.sf2 --out-dir FluidR3_catalogs --source-name FluidR3
```

Expected archive SHA-256: `2621acaa1c78e4abdb24bdd163230cc577e61276936d6aa6e3180582142f0343`.

The input GM SoundFont SHA-256 is `74594e8f4250680adf590507a306655a299935343583256f3b722c48a1bc1cb0`; its source `COPYING` SHA-256 is `8ef830b65c97a976b86e34bb5fde08d99dfb1db13c4149b5b20bc837ac6c4568`. The exact source notice is retained in [licenses/FluidR3_COPYING.txt](../licenses/FluidR3_COPYING.txt).

## Catalog inventory

| Catalog | Size (bytes) | Presets | Instruments | Samples |
|---|---:|---:|---:|---:|
| FluidR3_Pianos.sf2 | 19,068,720 | 11 | 11 | 119 |
| FluidR3_ChromaticPercussion.sf2 | 7,213,530 | 9 | 9 | 108 |
| FluidR3_Organs.sf2 | 13,434,372 | 12 | 11 | 105 |
| FluidR3_Guitars.sf2 | 13,365,968 | 15 | 14 | 92 |
| FluidR3_Bass.sf2 | 9,771,536 | 10 | 9 | 66 |
| FluidR3_Strings.sf2 | 24,121,056 | 9 | 9 | 207 |
| FluidR3_EnsemblesandChoirs.sf2 | 16,155,236 | 10 | 12 | 115 |
| FluidR3_Brass.sf2 | 7,536,354 | 11 | 14 | 69 |
| FluidR3_Reeds.sf2 | 19,363,024 | 8 | 8 | 211 |
| FluidR3_FlutesandPipes.sf2 | 4,537,428 | 8 | 8 | 68 |
| FluidR3_SynthLeads.sf2 | 1,490,698 | 9 | 13 | 47 |
| FluidR3_SynthPads.sf2 | 2,383,106 | 8 | 8 | 23 |
| FluidR3_SynthEffects.sf2 | 7,764,582 | 8 | 8 | 80 |
| FluidR3_EthnicInstruments.sf2 | 8,019,750 | 9 | 9 | 98 |
| FluidR3_Percussion.sf2 | 19,202,824 | 43 | 48 | 226 |
| FluidR3_SoundEffects.sf2 | 2,282,266 | 9 | 9 | 19 |
| **Combined** | **175,710,450** | **189** | **200** | **1,653** |

Source: 148,398,306 bytes, 189 presets, 193 instruments, and 1,418 samples. Every source preset is represented once. The 146 melodic/effect presets are consolidated to bank 0 and sequential program numbers within each family; all 43 percussion presets remain at bank 128 and their original program numbers. Names are preserved. `mapping-manifest.json` records source and target bank/program addresses, source identifiers, counts, file sizes, hashes, and sample overlap.

The combined catalogs are larger than the original because every file is independently self-contained. Exact source sample data reused in multiple catalogs accounts for 27,269,098 bytes (235 repeated sample occurrences); cross-catalog deduplication would require external/shared sample storage and would break standalone SF2 files. Unique PCM sample payload across all outputs is 148,065,656 bytes. Individual catalogs range from 1,490,698 to 24,121,056 bytes.

## Verification

- FluidSynth 2.4.4 loaded and enumerated every output catalog. `dsa.py inspect` found 189 total output presets, matching the 189 source presets.
- Same-settings FluidSynth renders for MIDI note 60, velocity 100, 44.1 kHz, gain 0.8, with reverb and chorus disabled, were sample-for-sample identical for all 189 presets after bank/program remapping.
- The existing `dsa.py render` utility rendered bank 128/program 0, note 36, velocity 80 from the source and curated percussion catalog to identical WAV SHA-256 `7b079d3231f84d5ee2c1ca52380ad3f0307e143d5a948f8fc3d35907903d1fe7`.
- Seven unit tests pass, including SF2 table rebuild and PCM-preservation checks. Catalog generation repeated with identical output SHA-256 values for all 16 files.
- Representative `FluidSynth` load measurements in this environment (Python 3.12.14, Linux, same process settings) were: source 0.4875 s / 178,432 KiB peak RSS; Pianos 0.0234 s / 41,728 KiB; Strings 0.0257 s / 46,592 KiB; Synth Leads 0.0155 s / 23,808 KiB; Percussion 0.0263 s / 43,904 KiB. These are single-run process measurements, not a controlled benchmark suite.

## Limitations and release

The equivalence sweep used one representative MIDI note per preset; it did not exhaustively test every key, velocity, controller, modulation route, or timing interaction. The splitter preserves SF2 generator and modulator records, but exhaustive standards-conformance and adversarial-file testing remain future work. Sample duplication is deliberately retained between standalone files.

Prepared redistribution ZIPs include the exact MIT notice, source/checksum information, mapping manifest, and included catalog files:

| Package | Size (bytes) | SHA-256 |
|---|---:|---|
| FluidR3_melodic.zip | 142,008,566 | `4c6fc960662b7e389848e6a811e8ac2e326f99e21bf51625e3f05dea17cb6c24` |
| FluidR3_percussion.zip | 12,964,492 | `7e05ed6569776ec8cb2c38bf0fb18ab1ddef1115bc2a2ec4a1233a150f1eba2e` |
| FluidR3_sound_effects.zip | 2,088,680 | `00a47dc8acdd798986c177e45d6b96b75b5941ed39c561c590c114ac2ae715d5` |

Catalog and package checksums are also in [manifests/FluidR3_artifacts.sha256](../manifests/FluidR3_artifacts.sha256). The manually triggered [GitHub Actions release workflow](../.github/workflows/dsa-04-fluidr3-release.yml) rebuilds and verifies these packages, publishes them under `dsa-04-fluidr3`, checks public URLs, and uploads a 90-day Actions artifact if release publication or URL checks fail. FluidR3 GM 3.1 includes Frank Wen's MIT notice. Preserve it in every redistributed package. MuseScore General HQ was not processed because its exact edition and matching license have not been verified. GeneralUser GS remains deferred. Do not merge catalogs across source libraries.

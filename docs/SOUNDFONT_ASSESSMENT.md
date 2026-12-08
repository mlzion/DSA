# DSA-01 SoundFont assessment

Review date: 2026-12-08. Source records are deliberately conservative: a listed download page is not evidence that the exact binary was acquired or that its samples can be redistributed independently.

## Findings

| Library | Authoritative source/version evidence | Availability / checksum | Percussion inventory | Velocity / synthesis | WAV redistribution |
|---|---|---|---|---|---|
| FluidR3 GM | Frank Wen's original Release 3 (2000–2002), source package version 3.1. Acquired from the Debian source pool at `https://cdn-fastly.deb.debian.org/debian/pool/main/f/fluid-soundfont/fluid-soundfont_3.1.orig.tar.gz`. Package `README` states it is the original Release 3 and cites the MIT license. | Source archive SHA-256 `2621acaa1c78e4abdb24bdd163230cc577e61276936d6aa6e3180582142f0343`; `FluidR3_GM.sf2` SHA-256 `74594e8f4250680adf590507a306655a299935343583256f3b722c48a1bc1cb0`. | FluidSynth 2.4.4 enumerated 189 total presets and 35 bank-128 percussion presets. Bank 128/program 0 is `Standard`; this DSA-03 prototype renders GM note numbers 35–81. FluidR3 also maps sound outside the GM Level 1 drum-note range; those keys are excluded from the Standard GM prototype. | SF2 velocity 40/80/120 outputs were measured. The aligned first-300-ms waveform correlation median across adjacent velocity pairs was 0.9999993 (minimum 0.9653); RMS increased monotonically for all 47 mapped notes. Results indicate primarily amplitude response, with no broad timbral layering. This rendering sweep does not statically decode every SF2 generator, exclusive class, or sample zone. | Included `COPYING` grants broad rights under MIT, conditioned on retaining copyright and permission notices in copies or substantial portions. The private evaluation ZIP includes the notice. Public release still requires the project's owner gate and rights review; this task is private evaluation only. |
| GeneralUser GS | Creator's [GeneralUser GS page](https://schristiancollins.com/generaluser.php). MuseScore handbook links to the creator's archive [GeneralUser_GS_1.442-MuseScore.zip](https://schristiancollins.com/soundfonts/GeneralUser_GS_1.442-MuseScore.zip), version 1.442. | The official URL returned the site HTML shell instead of a ZIP during this run. No binary checksum can be reported. | Not inventoried from source binary. The MuseScore handbook lists GeneralUser GS as an all-sounds SoundFont, but that does not enumerate drum programs. | Exact version's percussion velocity zones, modulators, envelopes, exclusive classes and stereo mappings remain uninspected. | The creator page/archive terms could not be retrieved for review. The MuseScore handbook explicitly warns its editors to consider each SoundFont's distribution terms. Rights to redistribute rendered isolated samples: **not established**. |
| MuseScore General HQ | The exact “HQ” edition/version could not be tied to an authoritative current download. The official [MuseScore 3 handbook](https://musescore.org/en/handbook/3/soundfonts-and-sfz-files) describes `MuseScore_General.sf3`, a bundled General MIDI file, but this is not evidence for a separately named HQ file. The [MuseScore 3.x sound directory](https://github.com/musescore/MuseScore/tree/3.x/share/sound) contains an old placeholder/FluidR3Mono derivative and is not the HQ binary. | Exact HQ source, version, and checksum: **not established**. | Not inventoried from the exact HQ binary. | The `FluidR3Mono_License.md` in the MuseScore repo says `MS_General.sf2` was alpha software and its licensing was still under discussion and might change before release. This is not a basis to infer licensing or synthesis details of a later HQ asset. | Rights for redistributing rendered HQ samples: **not established**. |

## Kit identity and duplicate analysis

FluidR3's program names expose Standard variants 0–7, Room variants 8–15, Power variants 16–19, Electronic 24, TR-808 25, Jazz 32–36, Brush 40–42, and Orchestra 48. Program-name overlap alone is not proof of duplication. The prototype had no exact duplicate WAV hashes across 141 note/layer outputs. A full cross-kit audio-similarity comparison was not part of DSA-03. GeneralUser GS and MuseScore General HQ remain uninspected because exact source binaries were not obtained.

## Acquisition and acceptance records

Do not put SF2 files in Git. For each acquired source, save the exact URL, retrieval date, version/vendor filename, SHA-256, license text or archived terms, and a short written ruling on whether isolated rendered sample redistribution is allowed. DSA-03 is a private evaluation under the verified FluidR3 MIT notice; public release remains outside this task.

### Verified reference links

- MuseScore SoundFonts handbook and its distribution reminder: <https://musescore.org/en/handbook/3/soundfonts-and-sfz-files>
- MuseScore 3.x FluidR3Mono derivative license and reproduced Fluid R3 copyright/license: <https://github.com/musescore/MuseScore/blob/3.x/share/sound/FluidR3Mono_License.md>
- MuseScore 3.x sound directory/placeholder note: <https://github.com/musescore/MuseScore/tree/3.x/share/sound>
- GeneralUser GS author page: <https://schristiancollins.com/generaluser.php>
- GeneralUser GS 1.442 archive link in MuseScore handbook: <https://schristiancollins.com/soundfonts/GeneralUser_GS_1.442-MuseScore.zip>

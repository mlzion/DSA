# DSA-01 SoundFont assessment

Review date: 2026-12-08. Source records are deliberately conservative: a listed download page is not evidence that the exact binary was acquired or that its samples can be redistributed independently.

## Findings

| Library | Authoritative source/version evidence | Availability / checksum | Percussion inventory | Velocity / synthesis | WAV redistribution |
|---|---|---|---|---|---|
| FluidR3 GM | Original Fluid R3 by Frank Wen (2000–2002). The upstream license text is reproduced in the [MuseScore 3.x FluidR3Mono license file](https://github.com/musescore/MuseScore/blob/3.x/share/sound/FluidR3Mono_License.md); this is an attribution source, not the original GM binary. | Exact authoritative download for `FluidR3_GM.sf2` was not verified or acquired in this run. Version/checksum: **not established**. | Not inventoried from the exact binary. Do not infer its presets or kits from the mono SF3 derivative. | Original SF2 supports key/velocity zones and modulators as an SF2 format; the exact drum kit's velocity zones, filters, envelopes, exclusive classes and stereo sample mappings remain uninspected. | The reproduced original MIT grant allows use, modification, distribution and sale, with copyright and permission notice included in copies or substantial portions. Whether isolated rendered drum notes constitute substantial portions is not expressly addressed; treat rights as **not cleared** until an owner/legal review accepts the attribution and derivative interpretation. |
| GeneralUser GS | Creator's [GeneralUser GS page](https://schristiancollins.com/generaluser.php). MuseScore handbook links to the creator's archive [GeneralUser_GS_1.442-MuseScore.zip](https://schristiancollins.com/soundfonts/GeneralUser_GS_1.442-MuseScore.zip), version 1.442. | The official URL returned the site HTML shell instead of a ZIP during this run. No binary checksum can be reported. | Not inventoried from source binary. The MuseScore handbook lists GeneralUser GS as an all-sounds SoundFont, but that does not enumerate drum programs. | Exact version's percussion velocity zones, modulators, envelopes, exclusive classes and stereo mappings remain uninspected. | The creator page/archive terms could not be retrieved for review. The MuseScore handbook explicitly warns its editors to consider each SoundFont's distribution terms. Rights to redistribute rendered isolated samples: **not established**. |
| MuseScore General HQ | The exact “HQ” edition/version could not be tied to an authoritative current download. The official [MuseScore 3 handbook](https://musescore.org/en/handbook/3/soundfonts-and-sfz-files) describes `MuseScore_General.sf3`, a bundled General MIDI file, but this is not evidence for a separately named HQ file. The [MuseScore 3.x sound directory](https://github.com/musescore/MuseScore/tree/3.x/share/sound) contains an old placeholder/FluidR3Mono derivative and is not the HQ binary. | Exact HQ source, version, and checksum: **not established**. | Not inventoried from the exact HQ binary. | The `FluidR3Mono_License.md` in the MuseScore repo says `MS_General.sf2` was alpha software and its licensing was still under discussion and might change before release. This is not a basis to infer licensing or synthesis details of a later HQ asset. | Rights for redistributing rendered HQ samples: **not established**. |

## Kit identity and duplicate analysis

No exact target SF2 binary was acquired for any of the three libraries, so there is no defensible kit-by-kit duplicate determination. Comparing preset names alone is insufficient: the same GM kit label can map to different sample zones, while renamed programs can share substantially identical audio. After source acceptance, record SF2 file hash, all bank/program/preset names, and per-note/velocity audio fingerprints. Compare rendered samples with identical settings and flag exact hashes plus high waveform similarity for human review.

## Acquisition and acceptance records

Do not put SF2 files in Git. For each acquired source, save the exact URL, retrieval date, version/vendor filename, SHA-256, license text or archived terms, and a short written ruling on whether isolated rendered sample redistribution is allowed. Until these fields are filled and accepted, DSA does not produce a redistributable package.

### Verified reference links

- MuseScore SoundFonts handbook and its distribution reminder: <https://musescore.org/en/handbook/3/soundfonts-and-sfz-files>
- MuseScore 3.x FluidR3Mono derivative license and reproduced Fluid R3 copyright/license: <https://github.com/musescore/MuseScore/blob/3.x/share/sound/FluidR3Mono_License.md>
- MuseScore 3.x sound directory/placeholder note: <https://github.com/musescore/MuseScore/tree/3.x/share/sound>
- GeneralUser GS author page: <https://schristiancollins.com/generaluser.php>
- GeneralUser GS 1.442 archive link in MuseScore handbook: <https://schristiancollins.com/soundfonts/GeneralUser_GS_1.442-MuseScore.zip>

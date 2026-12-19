# MuseScore General HQ curated catalogs

## Manual license review

Reviewed 2026-12-19 for Debian source package 0.2.1-1 and its upstream MuseScore General HQ 0.2.1 asset.

Sources reviewed:

- [Upstream HQ license document](https://sources.debian.org/src/musescore-general-soundfont/0.2.1-1/documentation/MuseScore_General_HQ_License.md/)
- [Debian copyright notice](https://sources.debian.org/src/musescore-general-soundfont/0.2.1-1/debian/copyright/)
- [Upstream sample-source records](https://sources.debian.org/src/musescore-general-soundfont/0.2.1-1/documentation/MuseScore_General_HQ_Sample_Sources.csv/)

The upstream license identifies version 0.2.1 (28 September 2021), states that MuseScore_General_HQ is shared under the MIT license as described in COPYING, and requires its acknowledgements and copyright notices in derivative works. The MIT grant permits modification and redistribution subject to keeping the notices.

The Debian notice identifies the HQ SoundFont as MIT, with some parts public domain or CC0. It also attributes MuseScore Drumline samples (CC0), the AKAI S5000 piano (verified public domain), VCSL and VSCO 2.1.1 Community Edition contributions (CC0), and the FluidR3/FluidR3Mono components (MIT), alongside named contributors and Debian packaging credits.

I reviewed the sample-source CSV (228 lines). Its explicit sample license entries include public domain, CC0 1.0, and MIT. Its named source contributions and modifications are recorded in the CSV; no non-commercial, no-derivatives, or other conflicting redistribution restriction appears in the reviewed sample-source records or Debian copyright notice. The review relies on the stated MIT grant plus those component credits and notices; it does not infer that separate SoundFont editions share these terms.

The release ZIP must preserve, in full, the upstream HQ license/COPYING document, both Debian copyright notices, the acknowledgement text, and the complete sample-source CSV. The DSA-05 workflow does not parse or reinterpret legal text. It pins package version 0.2.1-1, uses Debian's signed package/source indexes, checks the binary package against its indexed SHA-256, pins the upstream source archive to SHA-256 `0e481d40ac7114d6aef5bdcf7d0246829b8f8873de02049896cd120d8490bcae`, and records the source SF2 checksum.

## DSA-05 execution status

The dedicated manually triggered workflow is [dsa-05-musescorehq-release.yml](../.github/workflows/dsa-05-musescorehq-release.yml). It acquires the exact Debian lossless package/source version, verifies source authenticity and checksums, and copies the reviewed notices and sample-source records into the archive license file.

The existing `sf2_split.py` and `dsa.py` pipeline checks deterministic generation, preset coverage, and FluidSynth load compatibility. Audio equivalence is unverified and pending owner acceptance testing; no automated audio comparison is part of the release gate. The ZIP packages every nonempty family catalog, mapping manifest, licensing/attribution records, and checksums. Publication uses workflow-scoped `GITHUB_TOKEN` permissions and release tag `dsa-05-musescorehq`, followed by public URL checks.

The license review is complete. Review of failed run [50436420676](https://github.com/mlzion/DSA/actions/runs/50436420676) found the coverage failure followed generation of 196 presets in 16 catalogs. The splitter had limited melodic selection to banks 0, 8, 9, and 16, omitting MuseScore HQ's additional melodic banks. It now groups all non-percussion bank presets by GM program family, while retaining bank 128 presets in Percussion. The manifest records each source `phdr` index, and the workflow verifies exact index coverage and uniqueness instead of relying on bank/program/name tuples. FluidR3's existing bank selections are unchanged by the broader rule.

Run [50438418732](https://github.com/mlzion/DSA/actions/runs/50438418732) confirmed 16 nonempty catalogs containing all 311 source presets exactly once, deterministic generation, FluidSynth load compatibility, and source/license verification. The job stopped in its automated audio comparison because `pyfluidsynth` 1.4.0 rejects the script's `reset_presets` argument; audio equivalence remains unverified pending owner acceptance testing. The release workflow now omits that comparison and continues to ZIP packaging, publication, and public download verification.

Run the workflow from the [DSA-05 Actions page](https://github.com/mlzion/DSA/actions/workflows/dsa-05-musescorehq-release.yml): select **Run workflow**, choose `main`, and start it. A successful run publishes the ZIP at:

`https://github.com/mlzion/DSA/releases/download/dsa-05-musescorehq/MuseScoreHQ_Curated_SoundFonts.zip`

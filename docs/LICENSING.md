# Licensing and distribution gate

DSA code and SoundFont assets have separate rights. A license that permits making music with a SoundFont does not by itself answer whether a pack of isolated, individually triggered samples may be redistributed.

FluidR3 GM 3.1 was obtained from the Debian source pool. The exact 3.1 archive includes Frank Wen's MIT `COPYING`; the source `README` identifies the original Release 3. The notice grants use, modification, and distribution subject to retaining the copyright and permission notice in copies or substantial portions. DSA's FluidR3-derived SF2 catalogs preserve the source PCM and include the exact notice in each prepared package. The source-specific findings and hashes are recorded in [FLUIDR3_CURATED.md](FLUIDR3_CURATED.md). This records the included license text and source identity; it is not a legal opinion.

GeneralUser GS remains deferred. MuseScore General HQ 0.2.1 from Debian source package 0.2.1-1 has been manually reviewed; the upstream license grants modification and redistribution under MIT subject to retaining notices. The Debian notice identifies public-domain and CC0 components, and the sample-source CSV contains their detailed attributions. No conflicting non-commercial, no-derivatives, or other redistribution restriction was found in those reviewed records. See [MUSESCOREHQ_CURATED.md](MUSESCOREHQ_CURATED.md) for sources and findings. This review applies only to HQ 0.2.1, not to other MuseScore editions.

For FluidR3, include Frank Wen's exact `COPYING` notice in every archive. Source archive SHA-256: `2621acaa1c78e4abdb24bdd163230cc577e61276936d6aa6e3180582142f0343`; source SF2 SHA-256: `74594e8f4250680adf590507a306655a299935343583256f3b722c48a1bc1cb0`. For GeneralUser GS, retrieve and archive the creator's terms and determine their scope. For MuseScore General HQ, keep the exact 0.2.1 upstream MIT license/COPYING, both Debian copyright notices, and the sample-source CSV in the archive. Do not assume those terms cover the old `MS_General.sf2` alpha or `MuseScore_General.sf3`.

Acquisition record checklist:

1. Exact source URL, retrieval date, vendor filename, product version, and SHA-256.
2. License text as supplied with the exact source, including copyright and attribution notices.
3. Written determination covering rendering, redistribution of isolated samples, modification/resampling, and commercial use.
4. Include all required notices in the sample archive and manifest.
5. Record owner acceptance before public release.

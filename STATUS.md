# Project status

Updated: 2026-12-19

| Phase | State | Notes |
|---|---|---|
| DSA-01 SoundFont assessment | Partially complete | FluidR3 GM 3.1 source, version, checksum, and included MIT notice verified. MuseScore General HQ 0.2.1 license and Debian notices manually reviewed; source checksum/build pending. GeneralUser GS deferred. |
| DSA-02 WAV utility | Implemented and preserved | Offline FluidSynth ctypes renderer, preset enumeration, note probing, natural-tail trim, WAV/manifest diagnostics. |
| DSA-03 prototype | Complete | 47-note FluidR3 GM Standard kit, three velocities per note, with verification and reproduction records. |
| DSA-04 curated libraries | Owner accepted in SimpleDAW | FluidR3 GM 3.1 family catalogs were verified and accepted by the owner in SimpleDAW. See `docs/FLUIDR3_CURATED.md`. |
| DSA-05 MuseScore General HQ | Workflow ready; build pending | Dedicated manually triggered workflow added at `.github/workflows/dsa-05-musescorehq-release.yml`. It pins Debian package/source version 0.2.1-1, verifies signed-repository checksums, preserves the manually reviewed license and attribution records, then splits, verifies, packages, and publishes. Catalog/build results remain pending. |

Repository: [mlzion/DSA](https://github.com/mlzion/DSA), checked out from `main` at `8babcf277623113eda098713ad62dadb74d358dc` before these changes. No generated SF2 catalogs or WAV samples are committed to Git.
